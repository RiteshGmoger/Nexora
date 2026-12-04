"""AgentRouter's documented Anthropic Messages transport."""
import json

import httpx

URL = "https://agentrouter.org/v1/messages"


def request_for(credential, messages, max_tokens, streaming=False):
    system = "\n\n".join(row["content"] for row in messages if row["role"] == "system")
    conversation = [row for row in messages if row["role"] != "system"]
    body = {"model": credential.model, "max_tokens": max_tokens, "messages": conversation}
    if system:
        body["system"] = system
    if streaming:
        body["stream"] = True
    return (URL, {"Authorization": "Bearer " + credential.key, "anthropic-version": "2023-06-01"}, body)


def complete(client, connection, messages, max_tokens):
    url, headers, body = request_for(connection, messages, max_tokens)
    reply = client.post(url, headers=headers, json=body).raise_for_status()
    return "".join(block["text"] for block in reply.json()["content"] if block.get("type") == "text")


def stream(client, connection, messages):
    url, headers, body = request_for(connection, messages, 1400, streaming=True)
    with client.stream("POST", url, headers=headers, json=body) as reply:
        reply.raise_for_status()
        for line in reply.iter_lines():
            if not line.startswith("data:"):
                continue
            frame = json.loads(line[5:].strip())
            if frame.get("type") == "message_stop":
                return
            if frame.get("type") == "error":
                raise ValueError("Provider returned a stream error")
            delta = frame.get("delta") or {}
            if frame.get("type") == "content_block_delta" and delta.get("type") == "text_delta":
                yield delta.get("text", "")
    raise ValueError("Incomplete message stream")
