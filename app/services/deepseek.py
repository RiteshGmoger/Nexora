"""Server-side DeepSeek credentials and API transport."""
import json
import os
import stat
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import sleep

import httpx
from sqlalchemy.engine import make_url

BASE = "https://api.deepseek.com"
MODEL = "deepseek-v4-flash"


class ProviderError(Exception):
    def __init__(self, message, status=502):
        super().__init__(message)
        self.status = status


class KeyStore:
    def __init__(self, settings):
        database = make_url(settings.database_url)
        directory = Path(database.database).resolve().parent if database.get_backend_name() == "sqlite" and database.database not in (None, "", ":memory:") else Path("var").resolve()
        self.directory = Path(settings.deepseek_secrets_dir).expanduser().resolve() if settings.deepseek_secrets_dir else directory / "deepseek-keys"

    def path(self, user_id):
        return self.directory / user_id

    def get(self, user_id):
        path = self.path(user_id)
        try:
            with path.open() as file:
                if stat.S_IMODE(os.fstat(file.fileno()).st_mode) & 0o077:
                    raise ProviderError("The server's key file needs private permissions. Reconnect DeepSeek.", 503)
                return file.read(257).strip()
        except FileNotFoundError:
            return ""
        except OSError:
            raise ProviderError("Nexora could not read the saved DeepSeek key.", 503) from None

    def set(self, user_id, value):
        temp = None
        try:
            self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
            if stat.S_IMODE(self.directory.stat().st_mode) & 0o077:
                raise ProviderError("The server's key folder needs private permissions.", 503)
            with NamedTemporaryFile(mode="w", dir=self.directory, delete=False) as file:
                temp = Path(file.name)
                file.write(value)
                file.flush()
                os.fsync(file.fileno())
            temp.replace(self.path(user_id))
        except OSError:
            raise ProviderError("Nexora could not save the DeepSeek key on this server.", 503) from None
        finally:
            if temp:
                temp.unlink(missing_ok=True)

    def remove(self, user_id):
        try:
            self.path(user_id).unlink(missing_ok=True)
        except OSError:
            raise ProviderError("Nexora could not remove the saved DeepSeek key.", 503) from None


def provider_error(exc):
    code = exc.response.status_code if isinstance(exc, httpx.HTTPStatusError) else None
    if code in {401, 403}:
        return ProviderError("DeepSeek rejected this key. Check it or connect a new key.", 422)
    if code == 402:
        return ProviderError("Your DeepSeek account is out of credit. Add credit or change your key.", 402)
    if code == 429:
        return ProviderError("DeepSeek is receiving too many requests. Try again shortly.", 429)
    if isinstance(exc, httpx.TimeoutException):
        return ProviderError("DeepSeek took too long to reply. Try again.", 504)
    return ProviderError("DeepSeek could not reply. Try again in a moment.")


def request_body(messages, max_tokens):
    return {"model": MODEL, "messages": messages, "max_tokens": max_tokens,
            "thinking": {"type": "disabled"}}


def complete(key, messages, *, structured=False, max_tokens=900):
    body = request_body(messages, max_tokens)
    if structured:
        body["response_format"] = {"type": "json_object"}
    for attempt in range(2):
        try:
            with httpx.Client(timeout=httpx.Timeout(28, connect=6)) as client:
                reply = client.post(BASE + "/chat/completions", headers={"Authorization": "Bearer " + key}, json=body)
                reply.raise_for_status()
            content = reply.json()["choices"][0]["message"]["content"]
            if not isinstance(content, str) or not content.strip():
                raise ValueError("empty answer")
            return json.loads(content) if structured else content
        except (httpx.HTTPError, ValueError, KeyError, TypeError, IndexError) as exc:
            failure = provider_error(exc)
            if attempt or failure.status not in {502, 504} or max_tokens <= 8:
                raise failure from None
            sleep(.3)


def stream(key, messages):
    body = {**request_body(messages, 1400), "stream": True}
    try:
        with httpx.Client(timeout=httpx.Timeout(40, connect=6)) as client:
            with client.stream("POST", BASE + "/chat/completions", headers={"Authorization": "Bearer " + key}, json=body) as reply:
                reply.raise_for_status()
                for line in reply.iter_lines():
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        return
                    choices = json.loads(data).get("choices") or []
                    content = choices[0]["delta"].get("content") if choices else None
                    if isinstance(content, str) and content:
                        yield content
        raise ValueError("incomplete stream")
    except (httpx.HTTPError, ValueError, KeyError, TypeError, IndexError) as exc:
        raise provider_error(exc) from None


def test_connection(key):
    complete(key, [{"role": "user", "content": "Reply OK."}], max_tokens=8)
