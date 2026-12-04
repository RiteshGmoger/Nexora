from pathlib import Path
import json
import shutil
import stat

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.config import Settings
from app.dates import ist_today
from app.db.engine import make_engine
from app.main import create_app
from app.services import deepseek, resumes, sources
from tests.test_workspace import posting, register


def test_private_chat_and_strict_search(tmp_path, monkeypatch):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.sqlite3'}", boards="example=Example")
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
        first = say("Find internships")["results"]
        assert first["total"] == 15 and len(first["items"]) == 12
        assert len(client.get("/api/chat/jobs?offset=12").json()["items"]) == 3
        assert say("Only 2028")["results"]["total"] == 14
        assert calls[-1]["profile"]["graduation_year"] == 2028
        assert calls[-1]["search_filters"]["location"] == "Bangalore"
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
    monkeypatch.setattr(deepseek, "complete", lambda key, messages, **options: {"degree": "BCA", "name": "Test Student"})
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
        assert not client.get("/api/profile").json()["onboarding_done"]
        assert client.post(f"/api/resumes/{docx['id']}/confirm", json=result["draft"]).is_success
        assert client.get("/api/profile").json()["data"]["degree"] == "BCA"
