"""Server-side DeepSeek credentials and API transport."""
from dataclasses import dataclass, field
import json
import os
import stat
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import sleep

import httpx
from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy.engine import make_url

from app.services import router_claude, router_messages

BASE = "https://api.deepseek.com"
MODEL = "deepseek-v4-flash"
ENDPOINTS = {"deepseek": BASE, "agentrouter": "https://agentrouter.org/v1"}


@dataclass(frozen=True)
class Credential:
    key: str = field(repr=False)
    provider: str = "deepseek"
    model: str = MODEL
    route: str = "openai"

    @property
    def label(self):
        return "AgentRouter" if self.provider == "agentrouter" else "DeepSeek"


def credential(value):
    return value if isinstance(value, Credential) else Credential(value)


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

    def cipher(self, create=False):
        path = self.directory / ".encryption-key"
        if create and not path.exists():
            with NamedTemporaryFile(dir=self.directory) as temp:
                temp.write(Fernet.generate_key())
                temp.flush()
                os.fsync(temp.fileno())
                try:
                    os.link(temp.name, path)
                except FileExistsError:
                    pass
        with path.open("rb") as file:
            if stat.S_IMODE(os.fstat(file.fileno()).st_mode) & 0o077:
                raise ProviderError("The server's encryption key needs private permissions.", 503)
            return Fernet(file.read(100))

    def get(self, user_id):
        try:
            with self.path(user_id).open("rb") as file:
                if stat.S_IMODE(os.fstat(file.fileno()).st_mode) & 0o077:
                    raise ProviderError("The server's key file needs private permissions. Reconnect AI.", 503)
                value = file.read(4096).strip()
        except FileNotFoundError:
            return None
        except OSError:
            raise ProviderError("Nexora could not read the saved AI key.", 503) from None
        try:
            if value.startswith(b"encrypted:"):
                result = Credential(**json.loads(self.cipher().decrypt(value[10:])))
                if result.provider not in ENDPOINTS:
                    raise ValueError("Unknown provider")
                return result
            if value:
                result = Credential(value.decode())
                self.set(user_id, result)
                return result
            return None
        except (InvalidToken, OSError, ValueError, TypeError):
            raise ProviderError("The saved AI key could not be opened. Reconnect with your API key.", 503) from None

    def set(self, user_id, value):
        item = credential(value)
        temp = None
        try:
            self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
            if stat.S_IMODE(self.directory.stat().st_mode) & 0o077:
                raise ProviderError("The server's key folder needs private permissions.", 503)
            payload = json.dumps({"key": item.key, "provider": item.provider, "model": item.model, "route": item.route}).encode()
            encrypted = self.cipher(create=True).encrypt(payload)
            with NamedTemporaryFile(dir=self.directory, delete=False) as file:
                temp = Path(file.name)
                file.write(b"encrypted:" + encrypted)
                file.flush()
                os.fsync(file.fileno())
            temp.replace(self.path(user_id))
        except (ValueError, OSError):
            raise ProviderError("Nexora could not save the AI key on this server.", 503) from None
        finally:
            if temp:
                temp.unlink(missing_ok=True)

    def remove(self, user_id):
        try:
            self.path(user_id).unlink(missing_ok=True)
        except OSError:
            raise ProviderError("Nexora could not remove the saved DeepSeek key.", 503) from None


def provider_error(exc, provider):
    code = exc.response.status_code if isinstance(exc, httpx.HTTPStatusError) else None
    if code in {401, 403}:
        detail = ""
        try:
            error = exc.response.json().get("error", {})
            detail = str(error.get("message", "") if isinstance(error, dict) else error).lower()
        except (ValueError, AttributeError):
            pass
        if "client" in detail and ("not allowed" in detail or "unauthorized" in detail or "unsupported" in detail):
            return ProviderError(f"{provider} rejected this connection mode. For an AgentRouter key, try Claude Code or Anthropic Messages.", 422)
        return ProviderError(f"{provider} rejected the key on this connection. Check the token and try another AgentRouter connection mode if it works in Roamies.", 422)
    if code == 402:
        return ProviderError(f"Your {provider} account is out of credit. Add credit or change your key.", 402)
    if code == 429:
        return ProviderError(f"{provider} is receiving too many requests. Try again shortly.", 429)
    if isinstance(exc, httpx.TimeoutException):
        return ProviderError(f"{provider} took too long to reply. Try again.", 504)
    if code in {400, 404}:
        return ProviderError(f"{provider} did not accept this model or request. Check model access in your account.", 422)
    return ProviderError(f"{provider} could not reply. Try again in a moment.")


def request_body(via, messages, max_tokens):
    body = {"model": via.model, "messages": messages, "max_tokens": max_tokens}
    if via.provider == "deepseek":
        body["thinking"] = {"type": "disabled"}
    return body


def transport(via):
    headers = {"Authorization": "Bearer " + via.key}
    return ENDPOINTS[via.provider] + "/chat/completions", headers


def json_content(content):
    value = content.strip()
    if value.startswith("```") and value.endswith("```"):
        value = value.partition("\n")[2][:-3].strip()
    parsed = json.loads(value)
    if not isinstance(parsed, dict):
        raise ValueError("Expected a JSON object")
    return parsed


def complete(key, messages, *, structured=False, max_tokens=900):
    via = credential(key)
    if via.provider == "agentrouter" and via.route == "claude":
        try:
            content = router_claude.complete(via, messages)
            return json_content(content) if structured else content
        except router_claude.ClientError as exc:
            raise ProviderError(str(exc), exc.status) from None
        except ValueError:
            raise ProviderError("AgentRouter returned an incomplete structured answer. Try again.") from None
    endpoint, headers = transport(via)
    body = request_body(via, messages, max_tokens)
    if structured and via.provider == "deepseek":
        body["response_format"] = {"type": "json_object"}
    for attempt in range(2):
        try:
            with httpx.Client(timeout=httpx.Timeout(28, connect=6)) as client:
                if via.provider == "agentrouter" and via.route == "messages":
                    content = router_messages.complete(client, via, messages, max_tokens)
                else:
                    reply = client.post(endpoint, headers=headers, json=body).raise_for_status()
                    content = reply.json()["choices"][0]["message"]["content"]
            if not isinstance(content, str) or not content.strip():
                raise ValueError("empty answer")
            return json_content(content) if structured else content
        except (httpx.HTTPError, ValueError, KeyError, TypeError, IndexError) as exc:
            failure = provider_error(exc, via.label)
            if attempt or failure.status not in {502, 504} or max_tokens <= 48:
                raise failure from None
            sleep(.3)


def stream(key, messages):
    via = credential(key)
    if via.provider == "agentrouter" and via.route == "claude":
        yield complete(via, messages, max_tokens=1400)
        return
    if via.provider == "agentrouter" and via.route == "messages":
        try:
            with httpx.Client(timeout=httpx.Timeout(40, connect=6)) as client:
                yield from router_messages.stream(client, via, messages)
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
            raise provider_error(exc, via.label) from None
        return
    endpoint, headers = transport(via)
    body = {**request_body(via, messages, 1400), "stream": True}
    try:
        with httpx.Client(timeout=httpx.Timeout(40, connect=6)) as client:
            with client.stream("POST", endpoint, headers=headers, json=body) as reply:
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
        raise provider_error(exc, via.label) from None


def test_connection(key):
    reply = complete(key, [{"role": "user", "content": "Reply with only NEXORA_OK."}], max_tokens=32)
    if "NEXORA_OK" not in reply:
        raise ProviderError("The model replied, but the connection check did not match. Try again.")
