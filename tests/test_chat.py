import httpx
from pathlib import Path
import json
import shutil
import stat

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from sqlalchemy import text
from alembic import command
from alembic.config import Config

from app.config import Settings
from app.dates import ist_today
from app.db.engine import make_engine
from app.main import create_app
from app.services import deepseek, resumes, sources
from tests.test_workspace import posting, register


def test_private_chat_and_strict_search(tmp_path, monkeypatch):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.sqlite3'}", boards="example=Example", lever_boards="", ashby_boards="")
    fake_key = "fixture-key-only"
    second_key = "fixture-bad-key"
    calls = []

    def connect(key):
        if key != fake_key:
            raise deepseek.ProviderError("DeepSeek rejected this key.", 422)

    def complete(key, messages, **options):
        assert key == fake_key and options["structured"]
        prompt = json.loads(messages[-1]["content"])
        calls.append(prompt)
        message = prompt["message"]
        if message == "Where should I look?":
            return {"action": "ask", "question": "Which city should I search in?"}
        if message == "Save the first job":
            return {"action": "save", "references": [1]}
        if message == "Remind me about the interview":
            return {"action": "reminder", "references": [1], "date": ist_today().isoformat(), "reminder_type": "interview"}
        if message == "Make a preparation plan":
            return {"action": "plan", "references": [1], "career_id": "software"}
        if message == "Only 2028":
            return {"action": "search", "filters": {"years": [2028]}}
        return {"action": "search", "filters": {"location": "Bangalore", "employment": "Internship", "skills": ["Python"]}}

    monkeypatch.setattr(deepseek, "test_connection", connect)
    monkeypatch.setattr(deepseek, "complete", complete)
    monkeypatch.setattr(deepseek, "stream", lambda key, messages: iter(["Here are ", "your results."]))
    with TestClient(create_app(settings)) as client:
        assert client.get("/api/chat").status_code == 401
        user = register(client).json()["id"]
        assert client.post("/api/chat", json={"message": "Find me an internship"}).status_code == 409
        invalid = client.put("/api/chat/connection", json={"key": "secret with spaces"})
        assert invalid.status_code == 422 and "secret with spaces" not in invalid.text
        assert client.put("/api/chat/connection", json={"key": second_key}).status_code == 422
        assert client.put("/api/chat/connection", json={"key": fake_key}).json()["connected"]
        secret = Path(tmp_path / "deepseek-keys" / user)
        assert stat.S_IMODE(secret.stat().st_mode) == 0o600
        assert fake_key not in client.get("/api/chat/connection").text
        assert client.put("/api/profile", json={"name": "Test Student", "graduation_year": 2028, "skills": [{"name": "Python"}]}).is_success
        with Session(make_engine(settings.database_url)) as db:
            metadata = [{"name": "eligible graduation year", "value": "2028"}]
            sources.refresh(db, settings.boards, fetch=lambda _: [
                posting(100+i, f"https://example.test/jobs/{100+i}", metadata=metadata) for i in range(14)
            ] + [posting(42), posting(90, "https://example.test/jobs/90", location={"name": "Mumbai"}),
                 posting(43, "https://example.test/jobs/42?utm_source=copy")])

        def say(message):
            response = client.post("/api/chat", json={"message": message})
            assert response.is_success, response.text
            records = [json.loads(line) for line in response.text.splitlines()]
            assert records[-1]["type"] == "done", records
            assert any(row["type"] == "progress" for row in records)
            assert any(row["type"] == "delta" for row in records)
            return records[-1]

        assert say("Where should I look?")["messages"][-1]["content"] == "Which city should I search in?"
        first = say("Find internships in Bengaluru with Python")["results"]
        assert first["total"] == 15 and len(first["items"]) == 12
        assert len(client.get("/api/chat/jobs?offset=12").json()["items"]) == 3
        assert say("Only 2028")["results"]["total"] == 14
        assert calls[-1]["profile"]["graduation_year"] == 2028
        assert calls[-1]["search_filters"]["location"] == "Bengaluru"
        assert say("Save the first job")["messages"][-1]["content"].startswith("Saved")
        assert client.get("/api/applications").json()[0]["status"] == "Saved"
        assert "reminder" in say("Remind me about the interview")["messages"][-1]["content"]
        assert client.get("/api/applications").json()[0]["interview_on"] == ist_today().isoformat()
        assert say("Make a preparation plan")["messages"][-1]["checks"][-1].startswith("Saved")
        assert client.get("/api/roadmaps").json()[0]["tasks"]
        assert len(client.get("/api/chat").json()["messages"]) == 12
        assert fake_key not in client.get("/api/export").text
        with TestClient(create_app(settings)) as second:
            assert register(second, "two@example.test").is_success
            assert second.get("/api/chat").json()["messages"] == []
            assert not second.get("/api/chat/connection").json()["connected"]
        assert client.delete("/api/chat/connection").is_success
        assert not secret.exists()


def test_local_and_optional_ai_resume_review(tmp_path, monkeypatch):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.sqlite3'}")
    monkeypatch.setattr(deepseek, "test_connection", lambda key: None)
    monkeypatch.setattr(deepseek, "complete", lambda key, messages, **options: {"degree": "BCA", "name": "Test Student", "graduation_year": "unknown", "skills": ["Python", 4]})
    with TestClient(create_app(settings)) as client:
        assert register(client).is_success
        assert client.get("/api/profile").json()["data"]["degree"] == ""
        docx = client.post("/api/resumes", files={"file": ("test.docx", resumes.example_docx("Test Student"))}).json()
        assert docx["status"] == "review" and docx["extracted"]["degree"] == "B.Tech"
        if shutil.which("pdftotext") and shutil.which("pdfinfo"):
            content = b"BT /F1 14 Tf 70 750 Td (Test Student) Tj 0 -20 Td (Skills) Tj 0 -20 Td (Python) Tj ET"
            objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
                       b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
                       b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
                       b"<< /Length %d >>\nstream\n%s\nendstream" % (len(content), content)]
            pdf = b"%PDF-1.4\n" + b"".join(b"%d 0 obj\n%s\nendobj\n" % (i, obj) for i, obj in enumerate(objects, 1)) + b"trailer << /Root 1 0 R /Size 6 >>\n%%EOF\n"
            draft = client.post("/api/resumes", files={"file": ("test.pdf", pdf)}).json()
            assert draft["status"] == "review", draft
            assert draft["extracted"]["skills"][0]["name"] == "Python"
        assert client.put("/api/chat/connection", json={"key": "fixture-key-only"}).is_success
        result = client.post(f"/api/resumes/{docx['id']}/ai-draft").json()
        assert result["draft"]["degree"] == "BCA"
        assert result["draft"]["skills"][0]["name"] == "Python"
        assert "graduation_year" not in result["draft"]
        assert not client.get("/api/profile").json()["onboarding_done"]
        assert client.post(f"/api/resumes/{docx['id']}/confirm", json=result["draft"]).is_success
        assert client.get("/api/profile").json()["data"]["degree"] == "BCA"


def test_application_confirmation_assessment_and_mock_interview(tmp_path, monkeypatch):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.sqlite3'}", boards="example=Example",
                        lever_boards="", ashby_boards="")
    monkeypatch.setattr(deepseek, "test_connection", lambda key: None)

    def complete(key, messages, **_):
        payload = json.loads(messages[-1]["content"])
        if "message" not in payload:
            return {"feedback": "A set stores distinct values." if payload["answer"] else "",
                    "question": "" if payload["last"] else "How does a Python set work?"}
        options = {
            "Find Python internships": {"action": "search", "filters": {"location":"worldwide", "employment":"Internship"}},
            "I applied today": {"action": "update_application", "references": [1], "application_status":"Applied", "date":str(ist_today())},
            "Prepare me in 30 days": {"action":"plan", "references":[1], "days":30, "minutes":25, "career_id":"software"},
            "Check Python": {"action":"assess_skill", "interview_topic":"Python"},
            "Mock interview": {"action":"mock_interview", "interview_topic":"Python"},
        }
        return options[payload["message"]]

    monkeypatch.setattr(deepseek, "complete", complete)
    monkeypatch.setattr(deepseek, "stream", lambda key, messages: iter(["Here are the listings."]))
    with TestClient(create_app(settings)) as client:
        register(client)
        assert client.put("/api/chat/connection", json={"key":"fixture-key-only"}).is_success
        with Session(make_engine(settings.database_url)) as db:
            sources.refresh(db, settings.boards, fetch=lambda _: [posting()])

        def say(message, **payload):
            response = client.post("/api/chat", json={"message":message, **payload})
            assert response.is_success, response.text
            return json.loads(response.text.splitlines()[-1])

        first = say("Find Python internships")
        assert first["results"]["total"] == 1
        staged = say("I applied today")
        assert staged["pending"]["fields"]["status"] == "Applied"
        assert client.get("/api/applications").json() == []
        stale = say("Confirm", confirm="approve", confirmation_id="0"*32)
        assert stale["status"] == 409
        accepted = say("Confirm", confirm="approve", confirmation_id=staged["pending"]["id"])
        assert accepted["pending"] is None
        assert client.get("/api/applications").json()[0]["applied_on"] == str(ist_today())
        assert "30-day" in say("Prepare me in 30 days")["messages"][-1]["content"]
        assert client.get("/api/roadmaps").json()[0]["days"] == 30
        assert "AI-generated" in say("Mock interview")["messages"][-1]["content"]
        for _ in range(3):
            say("It stores distinct values.")
        [session] = client.get("/api/interviews").json()
        assert len(session["answers"]) == 3 and session["questions"][0]["ai"]
        client.delete("/api/chat/connection")
        assert "Quick skill check" in say("Check my Python")["messages"][-1]["content"]
        assert say("2")["messages"][-1]["content"].startswith("Correct")
        assert client.get("/api/profile").json()["data"]["assessed_skills"] == ["python"]
        plan = client.get("/api/roadmaps").json()[0]
        assert any("Assessment follow-up" in task["detail"] for task in plan["tasks"])
        job_id = first["results"]["items"][0]["job"]["id"]
        assert client.post(f"/api/jobs/{job_id}/match").json()["practice"] == []
        assert client.get("/api/gaps/software", params={"opportunity_id": job_id}).json()["practice"] == []
        changed = client.put("/api/roadmaps/" + plan["id"], json={"role":"software", "days":21}).json()
        assert any("Assessment follow-up" in task["detail"] for task in changed["tasks"])

        assert "Quick skill check" in say("Check my DSA")["messages"][-1]["content"]
        assert "Practice ended" in say("stop interview")["messages"][-1]["content"]


def test_agentrouter_encryption_and_transport(tmp_path, monkeypatch):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.sqlite3'}")
    calls = []

    def handler(request):
        payload = json.loads(request.content)
        calls.append(request.url.path)
        assert request.url.host == "agentrouter.org"
        assert "thinking" not in payload and "response_format" not in payload
        if payload.get("stream"):
            return httpx.Response(200, content='data: {"choices":[{"delta":{"content":"Hello"}}]}\n\ndata: [DONE]\n\n')
        value = "NEXORA_OK" if "NEXORA_OK" in payload["messages"][-1]["content"] else '{"ok":true}'
        return httpx.Response(200, json={"choices":[{"message":{"content":value}}]})

    factory = httpx.Client
    monkeypatch.setattr(deepseek.httpx, "Client", lambda **kwargs: factory(transport=httpx.MockTransport(handler), **kwargs))
    with TestClient(create_app(settings)) as client:
        user = register(client).json()["id"]
        secret = "agentrouter-fixture-key"
        response = client.put("/api/chat/connection", json={"provider":"agentrouter","key":secret})
        assert response.json()["provider"] == "agentrouter"
        assert secret not in response.text
        path = tmp_path / "deepseek-keys" / user
        assert path.read_bytes().startswith(b"encrypted:")
        assert secret.encode() not in path.read_bytes()
        key = deepseek.KeyStore(settings).get(user)
        assert key.key == secret
        assert list(deepseek.stream(key,[{"role":"user","content":"Hi"}])) == ["Hello"]
        assert calls == ["/v1/chat/completions"] * 2


def test_chat_profile_draft_and_certificate_stay_private(tmp_path, monkeypatch):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.sqlite3'}")
    monkeypatch.setattr(deepseek, "test_connection", lambda key: None)
    monkeypatch.setattr(deepseek, "complete", lambda *args, **kwargs:
                        {"action": "profile_update", "profile_patch": {"degree": "BTech", "branch": "CSE", "experience_years": 0}})
    with TestClient(create_app(settings)) as client:
        assert register(client).is_success
        assert client.put("/api/chat/connection", json={"key":"fixture-key-only"}).is_success

        def ask(message, **options):
            result = client.post("/api/chat", json={"message": message, **options})
            assert result.is_success, result.text
            return json.loads(result.text.splitlines()[-1])

        start = ask("Help me set up my profile", focus="profile")
        assert start["messages"][-1]["attachment"] == "resume"
        proposal = ask("BTech CSE and no experience")["pending"]
        assert proposal["kind"] == "profile"
        assert not client.get("/api/profile").json()["onboarding_done"]
        confirmed = ask("Confirm", confirm="approve", confirmation_id=proposal["id"])
        assert "What year will you graduate?" in confirmed["messages"][-1]["content"]
        assert client.get("/api/profile").json()["data"]["experience_years"] == 0

        data = resumes.example_docx("Test Student")
        certificate = client.post("/api/resumes?kind=certificate", files={"file":("certificate.docx",data)}).json()
        assert certificate["kind"] == "certificate" and certificate["extracted"]["certificate_lines"]
        assert client.post(f"/api/resumes/{certificate['id']}/confirm", json={}).status_code == 422
        confirm = f"/api/resumes/{certificate['id']}/confirm-certificate"
        with TestClient(create_app(settings)) as second:
            assert register(second,"other@example.test").is_success
            assert second.post(confirm,json={"title":"Python course"}).status_code == 404
        assert client.post(confirm,json={"title":"Python course"}).is_success
        saved = client.get("/api/profile").json()["data"]
        assert saved["certifications"] == ["Python course"]
        assert saved["degree"] == "BTech"


def test_agentrouter_messages_transport(monkeypatch):
    calls = []

    def handler(request):
        body = json.loads(request.content)
        calls.append(request.url.path)
        assert request.headers["anthropic-version"] == "2023-06-01"
        assert body["system"] == "Return JSON."
        assert body["messages"] == [{"role":"user","content":"Test"}]
        if body.get("stream"):
            return httpx.Response(200, content=(
                'data: {"type":"content_block_delta","delta":{"type":"text_delta","text":"Hello"}}\n\n'
                'data: {"type":"message_stop"}\n\n'))
        return httpx.Response(200,json={"content":[{"type":"text","text":'{"ok":true}'}]})

    factory = httpx.Client
    monkeypatch.setattr(deepseek.httpx,"Client",lambda **kwargs: factory(transport=httpx.MockTransport(handler), **kwargs))
    credential = deepseek.Credential("fixture-test-key","agentrouter","deepseek-v4.1-flash","messages")
    messages = [{"role":"system","content":"Return JSON."},{"role":"user","content":"Test"}]
    assert deepseek.complete(credential,messages,structured=True) == {"ok":True}
    assert list(deepseek.stream(credential,messages)) == ["Hello"]
    assert calls == ["/v1/messages"] * 2


def test_roamies_route_uses_only_configured_helper_and_key(monkeypatch, tmp_path):
    from app.services import router_claude

    credential = deepseek.Credential("fixture-test-key","agentrouter","deepseek-v4.1-flash","claude")
    (tmp_path / "node_modules" / "@anthropic-ai" / "claude-agent-sdk").mkdir(parents=True)
    monkeypatch.setattr(router_claude,"PROVIDER",tmp_path)
    monkeypatch.setattr(router_claude.shutil,"which",lambda _: "/test/node")
    monkeypatch.setenv("OTHER_SECRET","should not be forwarded")

    def helper(args, **kwargs):
        assert args == ["/test/node",str(tmp_path / "query.mjs")]
        assert kwargs["env"]["ANTHROPIC_BASE_URL"] == "https://agentrouter.org"
        assert kwargs["env"]["ANTHROPIC_AUTH_TOKEN"] == credential.key
        assert "OTHER_SECRET" not in kwargs["env"] and credential.key not in kwargs["input"]
        assert json.loads(kwargs["input"])["model"] == credential.model
        return router_claude.subprocess.CompletedProcess(args,0,'{"result":"{\\"ok\\":true}"}',"")

    monkeypatch.setattr(router_claude.subprocess,"run",helper)
    assert deepseek.complete(credential,[{"role":"user","content":"Test"}],structured=True) == {"ok":True}


def test_chat_threads_preserve_legacy_history_and_survive_deletion(tmp_path, monkeypatch):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.sqlite3'}", boards="", lever_boards="", ashby_boards="")
    engine = make_engine(settings.database_url)
    config = Config("alembic.ini")
    with engine.connect() as db:
        config.attributes["connection"] = db
        command.upgrade(config, "0005")
    with engine.begin() as db:
        db.execute(text("INSERT INTO users (id,email,password,name,demo,template,created_at) VALUES "
                        "('legacy','legacy@example.test','fixture','Legacy',0,0,CURRENT_TIMESTAMP)"))
        state = {"messages": [{"role":"user", "content":"Keep this message"}], "results":["gone-job"], "filters":{"location":"Bengaluru"}}
        db.execute(text("INSERT INTO chat_workspaces VALUES ('legacy', :state, 4)"), {"state": json.dumps(state)})
    monkeypatch.setattr(deepseek, "test_connection", lambda key: None)
    monkeypatch.setattr(deepseek, "complete", lambda *args, **kwargs: {"action":"ask", "question":"Which city?"})
    with TestClient(create_app(settings)) as first:
        with engine.connect() as db:
            assert json.loads(db.execute(text("SELECT state FROM chat_threads WHERE id='legacy'")).scalar()) == state
        register(first)
        assert first.put("/api/chat/connection", json={"key":"fixture-chat-tester"}).is_success
        one = first.post("/api/chat/threads").json()["id"]
        two = first.post("/api/chat/threads").json()["id"]
        sent = first.post("/api/chat?thread=" + one, json={"message":"Find internships"})
        assert json.loads(sent.text.splitlines()[-1])["id"] == one
        assert first.get("/api/chat?thread=" + two).json()["messages"] == []
        assert first.get("/api/chat/threads").json()[0]["title"] == "Find internships"
        assert len(first.get("/api/export").json()["chats"]) == 2
        with TestClient(create_app(settings)) as second:
            register(second, "other@example.test")
            assert second.get("/api/chat?thread=" + one).status_code == 404
            assert second.get("/api/chat/jobs?thread=" + one).status_code == 404
            assert second.delete("/api/chat/threads/" + one).status_code == 404
        assert first.delete("/api/chat/threads/" + one).status_code == 204
        assert first.get("/api/chat?thread=" + one).status_code == 404
        assert first.get("/api/chat?thread=" + two).json()["id"] == two
        assert first.get("/api/chat/connection").json()["connected"]


def test_interview_sources_without_a_second_model_call(tmp_path, monkeypatch):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.sqlite3'}", reddit_client_id="")
    monkeypatch.setattr(deepseek, "test_connection", lambda key: None)
    monkeypatch.setattr(deepseek, "complete", lambda *args, **kwargs:
                        {"action":"interview", "company":"Jane Street", "role":"Quantitative Trader"})
    def unavailable(*args):
        raise AssertionError("Source information and practice should survive an unavailable writer")
    monkeypatch.setattr(deepseek, "stream", unavailable)
    with TestClient(create_app(settings)) as client:
        register(client)
        assert client.put("/api/chat/connection", json={"key":"fixture-chat-tester"}).is_success
        response = client.post("/api/chat", json={"message":"Give me real trading interview questions"})
        answer = json.loads(response.text.splitlines()[-1])["messages"][-1]
        assert "Practice questions" in answer["content"]
        assert any(row["kind"] == "Official practice material" for row in answer["sources"])
        assert not any("Candidate" in row["kind"] for row in answer["sources"])


def test_resume_coach_uses_the_confirmed_profile_with_consent(tmp_path, monkeypatch):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.sqlite3'}")
    used = []
    monkeypatch.setattr(deepseek, "test_connection", lambda key: None)

    def reply(key, messages, **options):
        used.append(json.loads(messages[-1]["content"]))
        return "Lead with your Python coursework."

    monkeypatch.setattr(deepseek, "complete", reply)
    with TestClient(create_app(settings)) as client:
        register(client)
        client.put("/api/profile", json={"skills":[{"name":"Python"}]})
        assert client.put("/api/chat/connection", json={"key":"fixture-coach-tester"}).is_success
        payload = {"mode":"resume", "text":"Class coursework", "target":"Intern"}
        assert client.post("/api/coach", json=payload).json()["provider"] == "Local suggestions"
        assert not used
        payload["external_consent"] = True
        assert client.post("/api/coach", json=payload).json()["provider"] == "DeepSeek"
        assert used[0]["confirmed_profile"]["skills"][0]["name"] == "Python"

        def unavailable(*args, **kwargs):
            raise deepseek.ProviderError("Provider busy", 429)

        monkeypatch.setattr(deepseek, "complete", unavailable)
        assert client.post("/api/coach", json=payload).json()["provider"] == "Local tips · AI unavailable"
        upload = client.post("/api/resumes", files={"file": ("profile.docx", resumes.example_docx("Test Student"))}).json()
        assert client.post(f"/api/resumes/{upload['id']}/ai-draft").status_code == 429
        assert client.post(f"/api/resumes/{upload['id']}/confirm", json=upload["extracted"]).is_success


def test_broad_search_correction_and_full_catalogue(tmp_path, monkeypatch):
    from app.db.models import ChatThread, Opportunity, Source

    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.sqlite3'}", boards="", lever_boards="", ashby_boards="")
    monkeypatch.setattr(deepseek, "test_connection", lambda key: None)
    def route(key, messages, **kwargs):
        message = json.loads(messages[-1]["content"])["message"]
        if message == "Show me job 2050":
            return {"action": "job", "references": [2050]}
        return {"action":"search", "filters":{"employment":"Internship","years":[2028],
                "minimum_monthly_inr":20000,"no_experience":True,"location":"London","skills":["Python"]}}
    monkeypatch.setattr(deepseek, "complete", route)
    monkeypatch.setattr(deepseek, "stream", lambda key, messages: iter(["Check the listed requirements."]))
    app = create_app(settings)
    with TestClient(app) as client:
        assert register(client).is_success
        assert client.put("/api/profile", json={"graduation_year":2028, "skills":[{"name":"Python"}]}).is_success
        assert client.put("/api/chat/connection", json={"key":"fixture-chat-tester"}).is_success
        thread = client.post("/api/chat/threads").json()["id"]
        with Session(app.state.engine) as db:
            db.add(Source(id="test-board", label="Test employer"))
            db.flush()
            db.add_all(Opportunity(source_id="test-board", title=f"Software Engineer {index:04}", company="Test Employer", external_id=str(index),
                                  url_key=str(index), description="", employment="Full-Time: New Grad" if index % 2 else None)
                       for index in range(2051))
            db.add(Opportunity(source_id="test-board", title="Summer Intern", company="Test Employer", external_id="intern",
                               url_key="intern", description="", employment="Summer Internship"))
            db.get(ChatThread, thread).state = {"filters":{"employment":"Internship","years":[2028]}}
            db.commit()

        def say(message):
            result = client.post("/api/chat", params={"thread":thread}, json={"message":message})
            assert result.is_success, result.text
            return json.loads(result.text.splitlines()[-1])

        correction = say("i dint ask for internship bro what u doing?")
        assert correction["filters"] == {"exclude_internships":True}
        assert correction["results"]["checked"] == 2052 and correction["results"]["total"] == 2051
        assert "pay" not in correction["messages"][-1]["content"].casefold()
        broad = say("can u hep me find job and all")
        assert broad["filters"] == {} and broad["results"]["total"] == 2052
        assert broad["messages"][-1]["search"]["matched"] == 2052
        assert client.get("/api/chat/jobs", params={"thread":thread,"offset":2040}).json()["next"] is None
        assert say("Show me job 2050")["selected"]
        guarded = say("Find software engineering jobs")
        assert guarded["filters"] == {"role":"software engineering"}
        listed = client.get("/api/jobs", params={"page_size":30, "offset":2040}).json()
        assert listed["total"] == 2052 and len(listed["items"]) == 12
        assert client.get("/api/jobs", params={"page_size":30,"employment":"Full-time"}).json()["total"] == 1025
        assert client.get("/api/jobs", params={"page_size":30,"employment":"Internship"}).json()["total"] == 1
        client.delete("/api/chat/connection")
        assert say("Make a 20-day study plan, 25 minutes a day")["type"] == "done"
        plan = client.get("/api/roadmaps").json()[0]
        assert plan["days"] == 20 and plan["minutes"] == 25
        assert max(task["minutes"] for task in plan["tasks"]) <= 25


def test_correction_keeps_explicit_non_internship_filters():
    from app.schemas import ChatIntent
    from app.services import chat

    filters, corrected = chat.search_filters("No internships", ChatIntent(action="search"),
                                             {"employment":"Full-time", "minimum_monthly_inr":25000})
    assert corrected
    assert filters == {"employment":"Full-time", "minimum_monthly_inr":25000, "exclude_internships":True}
