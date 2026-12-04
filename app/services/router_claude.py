"""Run a text-only Claude Code request against the AgentRouter endpoint."""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

PROVIDER = Path(__file__).resolve().parents[2] / "providers" / "agentrouter"
FORWARDED = {"PATH", "LANG", "LC_ALL", "HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY",
             "https_proxy", "http_proxy", "no_proxy", "SSL_CERT_FILE", "SSL_CERT_DIR", "NODE_EXTRA_CA_CERTS"}


class ClientError(Exception):
    def __init__(self, message, status=502):
        super().__init__(message)
        self.status = status


def failure(detail):
    if re.search(r"\b(?:401|403)\b|authentication|invalid.*key|unauthoriz", detail, re.I):
        return ClientError("AgentRouter refused the Claude Code connection. Check your key and account access.", 422)
    if re.search(r"\b(?:402|429)\b|credit|quota|rate limit", detail, re.I):
        return ClientError("AgentRouter reported a usage or credit limit.", 429)
    if "timed out" in detail.lower():
        return ClientError("AgentRouter did not answer through Claude Code in time. Check provider access or try another connection mode.", 504)
    return ClientError("AgentRouter could not answer through Claude Code. Check the selected model or try again.")


def complete(connection, messages):
    node = shutil.which("node")
    if not node or not (PROVIDER / "node_modules" / "@anthropic-ai" / "claude-agent-sdk").is_dir():
        raise ClientError("The AgentRouter helper is missing. Start Nexora with ./start to install it.", 503)
    executable = os.getenv("NEXORA_CLAUDE_CODE", "")
    if executable and not shutil.which(executable):
        raise ClientError("The configured Claude Code executable is unavailable.", 503)
    with TemporaryDirectory(prefix="nexora-router-") as directory:
        env = {name: value for name, value in os.environ.items() if name in FORWARDED}
        env.update(HOME=directory, CLAUDE_CONFIG_DIR=directory, ANTHROPIC_BASE_URL="https://agentrouter.org",
                   ANTHROPIC_AUTH_TOKEN=connection.key, ANTHROPIC_MODEL=connection.model,
                   DISABLE_AUTOUPDATER="1", DISABLE_TELEMETRY="1", DISABLE_ERROR_REPORTING="1",
                   CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
        args = [node, str(PROVIDER / "query.mjs")]
        try:
            request = {"model": connection.model, "messages": messages,
                       "executable": shutil.which(executable) if executable else None}
            run = subprocess.run(args, input=json.dumps(request, ensure_ascii=False), capture_output=True,
                                 text=True, cwd=directory, env=env, timeout=39)
        except subprocess.TimeoutExpired:
            raise ClientError("AgentRouter did not answer through Claude Code in time. Try Anthropic Messages or check your account.", 504) from None
        except OSError:
            raise ClientError("Nexora could not start the Claude Code connection.", 503) from None
        try:
            result = json.loads(run.stdout)
        except ValueError:
            raise failure(run.stderr[:5000]) from None
        if not isinstance(result, dict):
            raise failure("")
        if run.returncode or result.get("error") or not isinstance(result.get("result"), str):
            raise failure(str(result.get("error", ""))[:5000]) from None
        return result["result"]
