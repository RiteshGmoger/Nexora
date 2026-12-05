"""Disposable browser-test server using a DeepSeek fixture and the regular API."""
import json

from app.main import app
from app.services import deepseek


def test_connection(key):
    if key != "mock-ok-browser":
        raise deepseek.ProviderError("DeepSeek rejected this key. Check it or connect a new key.", 422)


def complete(key, messages, **_):
    assert key == "mock-ok-browser"
    if messages[0]["content"].startswith("Return JSON for a resume"):
        return {"name": "UI Student", "degree": "BCA", "graduation_year": "not specified", "skills": ["Python", 4]}
    text = json.loads(messages[-1]["content"])["message"].lower()
    if "real interview" in text:
        return {"action":"interview", "company":"Jane Street", "role":"Quantitative Trader"}
    if "btech" in text:
        return {"action":"profile_update","profile_patch":{"degree":"BTech","branch":"CSE"}}
    if "which city" in text:
        return {"action": "ask", "question": "Which city should I search in?"}
    if "i applied today" in text:
        return {"action":"update_application","application_status":"Applied","date":json.loads(messages[-1]["content"])["today_ist"]}
    if "mumbai" in text:
        return {"action": "search", "filters": {"location": "Mumbai"}}
    return {"action": "search", "filters": {"company": "Cloudflare"}}


def stream(key, messages):
    assert key == "mock-ok-browser"
    yield "I checked the available information. "
    yield "Use the results or ask me a follow-up."


deepseek.test_connection = test_connection
deepseek.complete = complete
deepseek.stream = stream
