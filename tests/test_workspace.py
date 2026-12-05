from datetime import date, timedelta
from io import BytesIO
from types import SimpleNamespace
from zipfile import ZipFile

import httpx
import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import Settings
from app.db.engine import make_engine, migrate
from app.db.models import Opportunity, Source, User
from app.db.seed_demo import coverage, reset_demo, seed
from app.main import create_app
from app.services import career, coaching, resumes, sources


@pytest.fixture
def settings(tmp_path):
    return Settings(database_url=f"sqlite:///{tmp_path / 'nexora.sqlite3'}", boards="example=Example")


@pytest.fixture
def client(settings):
    with TestClient(create_app(settings)) as client:
        yield client


def register(client, email="one@example.test"):
    return client.post("/api/auth/register", json={"name": "Test Student", "email": email, "password": "local-test-password"})


def posting(id=42, url="https://example.test/jobs/42", **values):
    return {
        "id": id, "title": "Engineering Internship", "absolute_url": url,
        "location": {"name": "Bengaluru"}, "content": "<h2>Required skills</h2><p>Python</p>",
        **values,
    }


def test_auth_and_private_resume_review(client, settings):
    assert client.get("/api/profile").status_code == 401
    assert register(client).status_code == 201
    assert register(client).status_code == 409
    assert client.post("/api/auth/logout").is_success
    assert client.post("/api/auth/login", json={"email": "one@example.test", "password": "local-test-password"}).is_success
    assert client.put("/api/profile", headers={"Origin": "https://other.example.test"}, json={}).status_code == 403
    assert client.post("/api/auth/login", json={"email": "one@example.test", "password": "incorrect123"}).status_code == 401
    assert client.get("/api/jobs/orbit-swe").status_code == 404
    snapshot = client.get("/api/profile").json()
    contents = resumes.example_docx("Test Student")
    uploaded = client.post("/api/resumes", files={"file": ("sample.docx", contents)}).json()
    assert uploaded["status"] == "review"
    assert client.get("/api/profile").json() == snapshot
    assert client.post("/api/resumes", files={"file": ("duplicate.docx", contents)}).json()["id"] == uploaded["id"]
    path = "/api/resumes/" + uploaded["id"]
    assert client.get(path + "/download").content == contents
    assert client.get(path + "/download").headers["cache-control"] == "no-store"
    confirmed = {**snapshot["data"], **uploaded["extracted"], "graduation_year": 2028}
    assert client.post(path + "/confirm", json=confirmed).json()["onboarding_done"]
    assert client.get("/api/profile").json()["data"]["graduation_year"] == 2028
    with TestClient(create_app(settings)) as second:
        assert register(second, "two@example.test").status_code == 201
        assert second.get(path + "/download").status_code == 404
        assert second.delete(path).status_code == 404
        assert second.get("/api/export").json()["resumes"] == []
    assert client.delete("/api/account").status_code == 200
    assert client.get("/api/auth/me").status_code == 401
    with Session(make_engine(settings.database_url)) as db:
        assert db.execute(text("select count(*) from resumes where id = :id"), {"id": uploaded["id"]}).scalar() == 0


@pytest.mark.parametrize(
    ("filename", "body", "status", "message"),
    [
        ("resume.txt", b"text", 415, "PDF or DOCX"),
        ("corrupt.pdf", b"%PDF-1.7\nInvalid PDF", 201, "could not be read"),
        ("encrypted.docx", bytes.fromhex("d0cf11e0a1b11ae1"), 201, "password-protected"),
        ("corrupt.docx", b"bad zip", 201, "could not be read"),
    ],
)
def test_resume_input_errors(client, filename, body, status, message):
    assert register(client).status_code == 201
    result = client.post("/api/resumes", files={"file": (filename, body)})
    assert result.status_code == status
    assert message in (result.json().get("error") or result.json()["detail"])
    if status == 201:
        assert result.json()["status"] == "failed"


def test_empty_resume_is_editable_manually(client):
    archive = BytesIO()
    with ZipFile(archive, "w") as doc:
        doc.writestr("word/document.xml", f'<w:document xmlns:w="{resumes.WORD[1:-1]}"><w:body/></w:document>')
    assert register(client).status_code == 201
    response = client.post("/api/resumes", files={"file": ("empty.docx", archive.getvalue())})
    assert "No readable text" in response.json()["error"]
    assert client.put("/api/profile", json={"name": "Test Student"}).json()["onboarding_done"]


def test_source_refresh_deduplicates_and_preserves_catalogue_on_outage(settings):
    engine = make_engine(settings.database_url)
    migrate(engine)
    with Session(engine) as db:
        future = (date.today() + timedelta(days=2)).isoformat()
        rows = [
            posting(metadata=[{"name": "Employment Type", "value": "part_time"}, {"name": "Workplace Type", "value": "Remote"},
                              {"name": "Apply by", "value": future}]),
            posting(43, "https://example.test/jobs/42?utm_source=duplicate"),
            posting(44, "https://example.test/jobs/44"),
        ]
        assert sources.refresh(db, settings.boards, fetch=lambda _: rows)[0]["count"] == 2
        assert sources.refresh(db, settings.boards, fetch=lambda _: rows)[0]["count"] == 2
        job = db.query(Opportunity).filter_by(external_id="42").one()
        assert (job.employment, job.workplace, job.deadline) == ("Part-time", "Remote", future)
        assert job.url == rows[0]["absolute_url"]
        assert job.salary is None
        assert job.requirements["required"] == ["Python"]
        assert sources.refresh(db, settings.boards, fetch=lambda _: None)[0]["error"]
        assert job.status == "active"
        assert db.get(Source, "greenhouse:example").last_success
        assert sources.refresh(db, settings.boards, fetch=lambda _: [rows[0]])[0]["count"] == 1
        assert db.query(Opportunity).filter_by(external_id="44").one().status == "removed"
        job.deadline = (date.today() - timedelta(days=1)).isoformat()
        assert sources.status_of(job) == "expired"


def test_eligibility_and_skill_evidence_are_independent():
    requirements = {"years": [2028], "required": ["Python", "Git"], "preferred": ["SQL", "Python"]}
    profile = {"skills": [{"name": "Python", "evidence": "CSV validation"}, {"name": "SQL", "evidence": "", "resume_supported": True}]}
    unknown = career.assess(profile, requirements)
    assert unknown["eligibility"] == "Needs verification"
    assert unknown["compatibility"] == 50
    assert [row["state"] for row in unknown["evidence"]] == ["Demonstrated", "Missing evidence", "Declared"]
    assert unknown["evidence"][2]["resume_supported"]
    assert career.assess({**profile, "graduation_year": 2027}, requirements)["eligibility"] == "Requirements unmet"
    assert career.assess({**profile, "graduation_year": 2028}, requirements)["eligibility"] == "Listed requirements met"
    assert career.assess({}, {"experience_years": 0})["checks"][0]["state"] == "Met"
    assert career.assess({}, {"experience_years": 1})["checks"][0]["state"] == "Unverified"
    assert career.assess({"branch": "CSE"}, {"branches": ["Computer Science and Engineering"]})["checks"][0]["state"] == "Met"


def test_plan_links_only_supported_resources_and_checks():
    tasks = career.plan_tasks("backend", {}, 2, 25, "hands-on",
                              {"required": ["Kubernetes", "Unknown framework"], "preferred": ["dsa"]})
    by_key = {task["task_key"]: task for task in tasks}
    assert by_key["study:Kubernetes"]["resource"]["url"].startswith("https://kubernetes.io/")
    assert by_key["study:Unknown framework"]["resource"] == {}
    assert by_key["study:dsa"]["resource"]["url"].startswith("https://algs4.cs.princeton.edu/")
    assert by_key["checkpoint:data structures"]["resource"]["prompt"] == "Check my dsa"
    assert by_key["checkpoint:data structures"]["week"] >= by_key["study:dsa"]["week"]
    fallback = career.plan_tasks("backend", {}, 1, 15, "hands-on", {})
    assert fallback[0]["detail"].startswith("Suggested role practice.")
    covered = career.plan_tasks("backend", {"assessed_skills": ["python"]}, 1, 15, "hands-on", {"required": ["Python"]})
    assert [task["title"] for task in covered if task["task_key"].startswith("study:")] == ["Practice Python"]
    unassessed = career.plan_tasks("backend", {}, 1, 15, "hands-on", {"required": ["Kubernetes"]})
    assert next(task for task in unassessed if task["task_key"].startswith("checkpoint"))["resource"] == {}


def test_demo_reminders_are_private_and_read_state_persists(client, settings):
    assert client.post("/api/demo/arjun").status_code == 200
    [reminder] = client.get("/api/notifications").json()
    path = f"/api/notifications/{reminder['id']}/read"
    assert not reminder["read"]
    with TestClient(create_app(settings)) as second:
        assert second.post("/api/demo/arjun").status_code == 200
        assert second.put(path, json={"key": reminder["key"]}).status_code == 404
    for _ in range(2):
        assert client.put(path, json={"key": reminder["key"]}).json()["read"]
    assert client.get("/api/notifications").json()[0]["read"]
    assert client.put("/api/applications/orbit-swe", json={"status": "Assessment"}).status_code == 200
    assert client.put(path, json={"key": reminder["key"]}).status_code == 409
    assert not client.get("/api/notifications").json()[0]["read"]
    assert client.post("/api/demo/arjun").status_code == 200
    assert client.get("/api/notifications").json()[0]["id"] != reminder["id"]


def test_rerun_seed_and_upgrade_existing_database(settings):
    engine = make_engine(settings.database_url)
    config = Config("alembic.ini")
    with engine.connect() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "0001")
    with Session(engine) as db:
        db.add(User(email="existing@example.test", name="Existing student", password="fixture-only"))
        db.commit()
    migrate(engine)
    with Session(engine) as db:
        seed(db)
        counts = coverage(db)
        seed(db)
        assert coverage(db) == counts
        assert db.query(User).filter_by(email="existing@example.test").one().name == "Existing student"
        assert db.execute(text("select version_num from alembic_version")).scalar() == "0006"


def test_demo_reset_preserves_live_records(client, settings):
    assert register(client).status_code == 201
    personal = client.get("/api/auth/me").json()["id"]
    assert client.put("/api/profile", json={"name": "Test Student", "graduation_year": 2028}).status_code == 200
    engine = make_engine(settings.database_url)
    with Session(engine) as db:
        assert sources.refresh(db, settings.boards, fetch=lambda _: [posting()])[0]["count"] == 1
        old_persona = db.query(User).filter_by(email="arjun@demo.nexora.invalid").one().id
        reset_demo(db)
        assert db.query(User).filter_by(email="arjun@demo.nexora.invalid").one().id != old_persona
        assert db.get(User, personal)
    assert client.get("/api/profile").json()["data"]["graduation_year"] == 2028
    assert client.get("/api/jobs").json()[0]["url"] == "https://example.test/jobs/42"


@pytest.mark.parametrize("failure", ["timeout", "invalid"])
def test_coaching_falls_back_when_external_provider_fails(monkeypatch, failure):
    class Client:
        def __init__(self, **_): pass
        def __enter__(self): return self
        def __exit__(self, *_): pass
        def post(self, *_args, **_kwargs):
            if failure == "timeout":
                raise httpx.ReadTimeout("fixture timeout")
            return httpx.Response(200, request=httpx.Request("POST", "https://example.test"), json={"choices": []})

    from app.schemas import CoachInput

    request = CoachInput(mode="resume", target="Software engineering", text="I built and tested a parser", external_consent=True)
    assert coaching.coach(Settings(), request)["provider"] == "Local suggestions"
    monkeypatch.setattr(coaching.httpx, "Client", Client)
    result = coaching.coach(SimpleNamespace(ai_provider="openai-compatible", ai_key="fixture", ai_model="fixture",
        ai_timeout=1, ai_retries=0, ai_base="https://example.test"), request)
    assert result["provider"].startswith("Local fallback")
    assert result["cost"] is None
