"""Student workspace HTTP API."""
import asyncio
from contextlib import asynccontextmanager
from datetime import timedelta
import hashlib
import logging
from pathlib import Path
import secrets
from threading import Lock
from typing import Literal
from urllib.parse import quote

import httpx

from fastapi import Depends, FastAPI, File, HTTPException, Query, Request, Response, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.responses import JSONResponse
from sqlalchemy import delete, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import Settings
from app.dates import ist_today
from app.chat_routes import install as install_chat
from app.db.engine import make_engine, migrate
from app.db.models import (
    Application, ApplicationEvent, Assessment, Audit, ChatThread, Interview, Opportunity, Profile, Resume, Roadmap,
    SessionToken, Source, Task, User, now,
)
from app.db.seed_demo import PERSONAS, copy_workspace, demo_email, seed
from app.schemas import (
    ApplicationInput, CareerInput, CertificateInput, CoachInput, InterviewAnswer, InterviewStart, Login, PlanInput,
    ProfileData, Register, ReminderRead, TaskInput,
)
from app.security import RateLimit, password_hash, password_matches, student_policy, token_digest
from app.services import career, chat, coaching, deepseek, link_checks, reminders, resumes, sources

logger = logging.getLogger("nexora")


def record(model, *omit):
    return {col.name: getattr(model, col.name) for col in model.__table__.columns if col.name not in omit}


def public_user(user):
    return dict(id=user.id, name=user.name, email=None if user.demo else user.email, demo=user.demo)


def audit(db, user, action, detail=None):
    db.add(Audit(user_id=user.id, action=action, detail=detail or {}))


def job_dict(job, source):
    return {**record(job, "url_key"), "employment": sources.job_type(job.employment, job.title), "status": sources.status_of(job), "demo": source.demo, "source": source.label,
            "source_url": source.url, "source_error": source.error}


def resume_dict(row):
    return {**record(row, "content", "sha256", "user_id"), "kind": row.kind or "resume"}


def selected_role(key):
    if key not in career.CATALOG:
        raise HTTPException(422, "Choose a career path from the list.")
    return career.CATALOG[key]


def create_app(settings=None):
    settings = settings or Settings()
    engine = make_engine(settings.database_url)
    private_records = student_policy()
    auth_rate, ai_rate, refresh_rate = (RateLimit() for _ in range(3))
    refresh_lock = Lock()
    dummy_hash = password_hash(secrets.token_urlsafe(24))

    def refresh_if_stale():
        with refresh_lock, Session(engine) as db:
            stale = sources.stale_targets(db, sources.targets_for(settings), settings.background_refresh)
            if stale:
                db.rollback()
                sources.refresh(db, stale)

    async def refresh_loop():
        while True:
            try:
                await asyncio.to_thread(refresh_if_stale)
            except Exception:
                logger.exception("Scheduled employer board refresh failed")
            await asyncio.sleep(max(1, settings.background_refresh) * 60)

    @asynccontextmanager
    async def lifespan(_):
        migrate(engine)
        if settings.demo_enabled:
            with Session(engine) as db:
                seed(db)
        worker = asyncio.create_task(refresh_loop()) if settings.background_refresh > 0 else None
        try:
            yield
        finally:
            if worker:
                worker.cancel()
                await asyncio.gather(worker, return_exceptions=True)
            engine.dispose()

    api = FastAPI(title="Nexora CareerBridge", lifespan=lifespan)
    api.state.engine = engine

    @api.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        if request.url.path == "/api/chat/connection":
            return JSONResponse({"detail": "Enter a valid provider and API key."}, status_code=422)
        return await request_validation_exception_handler(request, exc)

    @api.middleware("http")
    async def boundary(request, call_next):
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            origin = request.headers.get("origin")
            local_aliases = set()
            if settings.public_origin.startswith(("http://localhost:", "http://127.0.0.1:")):
                port = settings.public_origin.rsplit(":", 1)[-1]
                if port.isdecimal():
                    local_aliases = {f"http://127.0.0.1:{port}", f"http://localhost:{port}"}
            if origin and origin not in {settings.public_origin, *local_aliases}:
                return JSONResponse({"detail": "This request must come from the Nexora site."}, status_code=403)
            limit = request.headers.get("content-length")
            if limit and limit.isdecimal() and int(limit) > resumes.MAX_FILE + 100_000:
                return JSONResponse({"detail": "This request is too large."}, status_code=413)
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        if request.url.path.startswith("/api"):
            response.headers["Cache-Control"] = "no-store"
        return response

    def database():
        with Session(engine, expire_on_commit=False) as db:
            yield db

    Db = Depends(database)

    def auth_user(request: Request, db: Session = Db):
        token = request.cookies.get("nexora_session")
        entry = db.get(SessionToken, token_digest(token)) if token else None
        user = db.get(User, entry.user_id) if entry and entry.expires_at > now() else None
        if user is None or user.template or (user.demo and not settings.demo_enabled):
            raise HTTPException(401, "Sign in to open your workspace.")
        return user

    Student = Depends(auth_user)

    def auth_throttle(request):
        if not auth_rate.allow(request.client.host if request.client else "local", 24):
            raise HTTPException(429, "Too many sign-in attempts. Try again shortly.")

    def sign_in(user, request, response, db):
        if user.demo:
            # Bound the lifetime of inactive temporary workspaces.
            expired = select(User.id).where(User.demo.is_(True), User.template.is_(False),
                User.created_at < now() - timedelta(days=7))
            for user_id in db.scalars(expired):
                api.state.deepseek_keys.remove(user_id)
            db.execute(delete(User).where(User.id.in_(expired)))
        previous = request.cookies.get("nexora_session")
        if previous:
            db.execute(delete(SessionToken).where(SessionToken.digest == token_digest(previous)))
        db.execute(delete(SessionToken).where(SessionToken.expires_at < now()))
        token = secrets.token_urlsafe(32)
        db.add(SessionToken(digest=token_digest(token), user_id=user.id, expires_at=now() + timedelta(days=7)))
        db.commit()
        response.set_cookie("nexora_session", token, max_age=604800, httponly=True, secure=settings.secure_cookie, samesite="lax")
        return public_user(user)

    def profile_of(db, user):
        return db.get(Profile, user.id)

    def owned(db, model, key, user):
        row = db.get(model, key)
        if row is None or not private_records.enforce(user.id, row, "access"):
            raise HTTPException(404, "This record could not be found.")
        return row

    def visible_job(db, key, user):
        row = db.get(Opportunity, key)
        source = db.get(Source, row.source_id) if row else None
        if row is None or source is None or (source.demo and not user.demo):
            raise HTTPException(404, "This opportunity could not be found.")
        return row, source

    def app_dict(db, item):
        row = db.get(Opportunity, item.opportunity_id)
        history = db.scalars(select(ApplicationEvent).where(ApplicationEvent.application_id == item.id).order_by(ApplicationEvent.created_at, ApplicationEvent.id))
        return {**record(item, "user_id", "reminder_read_key"), "job": job_dict(row, db.get(Source, row.source_id)),
                "history": [record(event, "application_id") for event in history],
                "needs_attention": reminders.due_reminder(item, row) is not None}

    def plan_dict(db, plan):
        tasks = db.scalars(select(Task).where(Task.roadmap_id == plan.id))
        order = {"study": 0, "checkpoint": 1, "project": 2, "interview": 3}
        tasks = sorted(tasks, key=lambda task: (task.week, order.get(task.task_key.split(":", 1)[0], 4), task.task_key))
        job = db.get(Opportunity, plan.opportunity_id) if plan.opportunity_id else None
        return {**record(plan, "user_id"), "job_title": job.title if job else None,
                "job_company": job.company if job else None, "tasks": [record(task, "roadmap_id") for task in tasks]}

    @api.get("/api/health")
    def health():
        return {"status": "ok", "demo_enabled": settings.demo_enabled}

    @api.post("/api/auth/register", status_code=201)
    def register(input: Register, request: Request, response: Response, db: Session = Db):
        auth_throttle(request)
        if input.email.endswith(("@demo.nexora.invalid", "@session.nexora.invalid")):
            raise HTTPException(422, "Use a personal email address.")
        user = User(name=input.name, email=input.email, password=password_hash(input.password))
        db.add(user)
        try:
            db.flush()
        except IntegrityError as exc:
            raise HTTPException(409, "An account already exists for this email.") from exc
        db.add(Profile(user_id=user.id, data=ProfileData(name=input.name).model_dump()))
        return sign_in(user, request, response, db)

    @api.post("/api/auth/login")
    def login(input: Login, request: Request, response: Response, db: Session = Db):
        auth_throttle(request)
        user = db.scalar(select(User).where(User.email == input.email))
        valid = password_matches(input.password, user.password if user else dummy_hash)
        if not user or not valid or (user.demo and (not settings.demo_enabled or not user.template)):
            raise HTTPException(401, "Email or password is incorrect.")
        if user.template:
            user = copy_workspace(db, user.email.split("@")[0])
        return sign_in(user, request, response, db)

    @api.post("/api/auth/logout")
    def logout(request: Request, response: Response, db: Session = Db):
        token = request.cookies.get("nexora_session")
        if token:
            db.execute(delete(SessionToken).where(SessionToken.digest == token_digest(token)))
            db.commit()
        response.delete_cookie("nexora_session")
        return {"ok": True}

    @api.get("/api/auth/me")
    def me(user: User = Student):
        return public_user(user)

    @api.get("/api/demo/personas")
    def personas():
        return [dict(id=key, name=name, role=role, description=detail) for key, (name, role, detail) in PERSONAS.items()] if settings.demo_enabled else []

    @api.post("/api/demo/{key}")
    def enter_demo(key: str, request: Request, response: Response, db: Session = Db):
        auth_throttle(request)
        user = copy_workspace(db, key) if settings.demo_enabled and key in PERSONAS else None
        if user is None:
            raise HTTPException(404, "This demo persona is unavailable.")
        return sign_in(user, request, response, db)

    @api.get("/api/showcase")
    def showcase(db: Session = Db):
        if not settings.demo_enabled:
            raise HTTPException(404, "The interactive showcase is disabled.")
        user = db.scalar(select(User).where(User.email == demo_email("arjun"), User.template.is_(True), User.demo.is_(True)))
        if user is None:
            raise HTTPException(503, "Demo data is being prepared.")
        prospect, source = visible_job(db, "orbit-swe", user)
        draft = db.scalar(select(Resume).where(Resume.user_id == user.id))
        plan = db.scalar(select(Roadmap).where(Roadmap.user_id == user.id))
        match = db.scalar(select(Assessment).where(Assessment.user_id == user.id, Assessment.opportunity_id == prospect.id))
        app = db.scalar(select(Application).where(Application.user_id == user.id, Application.opportunity_id == prospect.id))
        demo_interview = db.scalar(select(Interview).where(Interview.user_id == user.id))
        profile = profile_of(db, user).data
        return dict(job=job_dict(prospect, source), resume=resume_dict(draft), profile=profile,
            match=match.result, plan=plan_dict(db, plan), application=app_dict(db, app),
            interview=record(demo_interview, "user_id"), careers=career.recommend(profile, []))

    @api.get("/api/profile")
    def get_profile(db: Session = Db, user: User = Student):
        return record(profile_of(db, user), "user_id")

    def profile_data(input, profile, resume=None):
        data = input.model_dump()
        evidence = {item["name"].casefold() for item in profile.data.get("skills", []) if item.get("resume_supported")}
        if resume:
            evidence.update(item["name"].casefold() for item in resume.extracted.get("skills", []))
        for item in data["skills"]:
            item["resume_supported"] = item["name"].casefold() in evidence
        if profile.data.get("assessed_skills"):
            data["assessed_skills"] = profile.data["assessed_skills"]
        return data

    @api.put("/api/profile")
    def update_profile(input: ProfileData, db: Session = Db, user: User = Student):
        return save_profile(input, db, user)

    def save_profile(input, db, user, *, commit=True):
        if input.target:
            selected_role(input.target)
        profile = profile_of(db, user)
        profile.data = profile_data(input, profile)
        profile.onboarding_done = True
        if input.name:
            user.name = input.name
        audit(db, user, "profile.updated")
        if commit:
            db.commit()
        return record(profile, "user_id")

    @api.get("/api/resumes")
    def list_resumes(db: Session = Db, user: User = Student):
        return [resume_dict(row) for row in db.scalars(select(Resume).where(Resume.user_id == user.id).order_by(Resume.version.desc()))]

    @api.post("/api/resumes", status_code=201)
    def upload(file: UploadFile = File(...), kind: Literal["resume", "certificate"] = "resume", db: Session = Db, user: User = Student):
        filename = Path((file.filename or "").replace("\\", "/")).name
        if len(filename) > 200 or Path(filename).suffix.lower() not in {".pdf", ".docx"}:
            raise HTTPException(415, "Upload a PDF or DOCX resume or certificate.")
        content = file.file.read(resumes.MAX_FILE + 1)
        if not content or len(content) > resumes.MAX_FILE:
            raise HTTPException(413, "Choose a file between 1 byte and 5 MB.")
        checksum = hashlib.sha256(content if kind == "resume" else b"certificate\0" + content).hexdigest()
        existing = db.scalar(select(Resume).where(Resume.user_id == user.id, Resume.sha256 == checksum))
        if existing:
            return resume_dict(existing)
        row = Resume(user_id=user.id, filename=filename, sha256=checksum, content=content, status="review", kind=kind)
        try:
            parse = resumes.extract if kind == "resume" else resumes.extract_certificate
            row.extracted = parse(filename, content, settings.parser)
        except (ValueError, RuntimeError) as exc:
            row.status = "failed"
            row.error = str(exc)
        row.version = (db.scalar(select(func.max(Resume.version)).where(Resume.user_id == user.id)) or 0) + 1
        db.add(row)
        try:
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            existing = db.scalar(select(Resume).where(Resume.user_id == user.id, Resume.sha256 == checksum))
            if existing:
                return resume_dict(existing)
            raise HTTPException(409, "Another upload finished first. Retry this upload.") from exc
        return resume_dict(row)

    @api.get("/api/resumes/{key}/download")
    def download_resume(key: str, db: Session = Db, user: User = Student):
        row = owned(db, Resume, key, user)
        content_type = "application/pdf" if row.filename.lower().endswith(".pdf") else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        return Response(row.content, media_type=content_type, headers={"Content-Disposition": "attachment; filename*=UTF-8''" + quote(row.filename)})

    @api.post("/api/resumes/{key}/confirm")
    def confirm_resume(key: str, input: ProfileData, thread: str | None = None, db: Session = Db, user: User = Student):
        row = owned(db, Resume, key, user)
        if row.status == "failed":
            raise HTTPException(409, "Upload a readable document or tell Nexora the details in chat.")
        if row.kind == "certificate":
            raise HTTPException(422, "Review this certificate in chat.")
        if input.target:
            selected_role(input.target)
        profile = profile_of(db, user)
        profile.data = profile_data(input, profile, row)
        profile.onboarding_done = True
        if input.name:
            user.name = input.name
        row.status = "confirmed"
        chat_row = owned(db, ChatThread, thread, user) if thread else db.scalar(
            select(ChatThread).where(ChatThread.user_id == user.id).order_by(ChatThread.updated_at.desc()).limit(1)
        )
        incomplete = not (profile.data.get("graduation_year") and profile.data.get("skills"))
        if not chat_row and incomplete:
            db.add(ChatThread(user_id=user.id, state={"profile_flow": True}))
        elif chat_row and bool(chat_row.state.get("profile_flow")) != incomplete:
            chat_row.state = {**chat_row.state, "profile_flow": incomplete}
            chat_row.revision += 1
        audit(db, user, "resume.confirmed", {"version": row.version})
        db.commit()
        return record(profile, "user_id")

    @api.post("/api/resumes/{key}/confirm-certificate")
    def confirm_certificate(key: str, input: CertificateInput, db: Session = Db, user: User = Student):
        row = owned(db, Resume, key, user)
        if row.kind != "certificate" or row.status == "failed":
            raise HTTPException(422, "Enter the name shown on a readable certificate.")
        profile = profile_of(db, user)
        entries = list(dict.fromkeys([*profile.data.get("certifications", []), input.title]))
        if len(entries) > 24:
            raise HTTPException(422, "Your profile already has 24 certificates.")
        profile.data = {**profile.data, "certifications": entries}
        row.status = "confirmed"
        audit(db, user, "certificate.confirmed", {"version": row.version})
        db.commit()
        return record(profile, "user_id")

    @api.delete("/api/resumes/{key}")
    def remove_resume(key: str, db: Session = Db, user: User = Student):
        db.delete(owned(db, Resume, key, user))
        audit(db, user, "resume.deleted")
        db.commit()
        return {"ok": True}

    @api.post("/api/careers")
    def careers(input: CareerInput, db: Session = Db, user: User = Student):
        interests = input.interests + input.strengths
        if input.goal:
            interests.append(input.goal)
        return career.recommend(profile_of(db, user).data, interests)

    @api.get("/api/gaps/{role}")
    def gaps(role: str, opportunity_id: str | None = None, db: Session = Db, user: User = Student):
        title, _, _, required, _ = selected_role(role)
        requirements = {"required": required[:3], "preferred": required[3:]}
        if opportunity_id:
            requirements = visible_job(db, opportunity_id, user)[0].requirements
        result = career.assess(profile_of(db, user).data, requirements)
        return {"title": title, **result, "practice": career.practice_priorities(result["evidence"])}

    @api.get("/api/jobs")
    def jobs(q: str = "", employment: str = "", workplace: str = "", category: str = "",
             scope: str = "all", order: str = "recent", show_closed: bool = False,
             page_size: int | None = Query(None, ge=1, le=150), offset: int = Query(0, ge=0),
             db: Session = Db, user: User = Student):
        linked = select(Opportunity, Source).join(Source)
        if not user.demo or scope == "live":
            linked = linked.where(Source.demo.is_(False))
        elif scope == "demo":
            linked = linked.where(Source.demo.is_(True))
        if scope == "saved":
            linked = linked.join(Application, Application.opportunity_id == Opportunity.id).where(Application.user_id == user.id, Application.status == "Saved")
        if q.strip():
            phrase = q.strip()[:120]
            linked = linked.where(or_(*(col.icontains(phrase, autoescape=True) for col in (Opportunity.title, Opportunity.company, Opportunity.location, Opportunity.description))))
        if not show_closed:
            linked = linked.where(Opportunity.status == "active", or_(Opportunity.deadline.is_(None), Opportunity.deadline >= ist_today().isoformat()))
        for text, col in ((workplace, Opportunity.workplace), (category, Opportunity.category)):
            if text:
                linked = linked.where(col.icontains(text[:100], autoescape=True))
        ordering = (Opportunity.title, Opportunity.id) if order == "title" else (Opportunity.verified_at.desc().nulls_last(), Opportunity.title, Opportunity.id)
        candidates = db.execute(linked.order_by(*ordering)).all()
        wanted_type = sources.employment_label(employment)
        if wanted_type:
            candidates = [(job, source) for job, source in candidates
                          if (sources.job_type(job.employment, job.title) or "").casefold() == wanted_type.casefold()]
        if order == "match":
            profile = profile_of(db, user).data
            eligibility = {"Listed requirements met": 0, "Needs verification": 1, "Requirements unmet": 2, "Listing closed": 3}

            def rank(item):
                job, _ = item
                result = career.assess(profile, job.requirements, location=job.location,
                    employment=job.employment, workplace=job.workplace, deadline=job.deadline, status=sources.status_of(job))
                compatibility = result["compatibility"]
                return (eligibility[result["eligibility"]], -(compatibility if compatibility is not None else -1), job.title, job.id)

            candidates.sort(key=rank)
        seen_urls = set()
        records = []
        for row, source in candidates:
            if row.url and row.url_key in seen_urls:
                continue
            if row.url:
                seen_urls.add(row.url_key)
            records.append((row, source))
        end = offset + (page_size or 150)
        items = [job_dict(row, source) for row, source in records[offset:end]]
        if page_size is None:
            return items
        return {"items": items, "total": len(records), "next": end if end < len(records) else None}

    @api.get("/api/jobs/{key}")
    def job_details(key: str, db: Session = Db, user: User = Student):
        row, source = visible_job(db, key, user)
        return job_dict(row, source)

    @api.get("/api/sources")
    def get_sources(db: Session = Db, user: User = Student):
        return [record(row) for row in db.scalars(select(Source).where(Source.demo.is_(False)))]

    @api.post("/api/sources/refresh")
    def refresh(db: Session = Db, user: User = Student):
        if user.demo:
            raise HTTPException(403, "Refresh public sources from a personal workspace.")
        if not refresh_rate.allow("catalogue", 1):
            raise HTTPException(429, "The source was checked recently. Try again in a minute.")
        with refresh_lock:
            results = sources.refresh(db, sources.targets_for(settings))
        return results

    @api.post("/api/jobs/{key}/check-link")
    def check_job_link(key: str, db: Session = Db, user: User = Student):
        job, source = visible_job(db, key, user)
        if source.demo:
            raise HTTPException(422, "This is a demo listing.")
        if job.link_checked_at and job.link_checked_at > now() - timedelta(minutes=15):
            return job_dict(job, source)
        if not refresh_rate.allow("link:" + user.id, 8):
            raise HTTPException(429, "You've checked several links. Try again in a minute.")
        url = job.apply_url or job.url
        if not url:
            raise HTTPException(422, "The employer did not publish a link.")
        db.rollback()
        with httpx.Client(timeout=httpx.Timeout(8, connect=5), headers={"User-Agent": "Mozilla/5.0 (compatible; NexoraJobLinkCheck/1.0)"}) as client:
            status, _ = link_checks.check(url, client)
        db.refresh(job)
        if (job.apply_url or job.url) == url:
            job.link_checked_at, job.link_status = now(), status
            db.commit()
        return job_dict(job, source)

    @api.post("/api/jobs/{key}/match")
    def match_job(key: str, db: Session = Db, user: User = Student):
        job, _ = visible_job(db, key, user)
        result = career.assess(profile_of(db, user).data, job.requirements, location=job.location, employment=job.employment, workplace=job.workplace,
            deadline=job.deadline, status=sources.status_of(job))
        assessment = db.scalar(select(Assessment).where(Assessment.user_id == user.id, Assessment.opportunity_id == key))
        if assessment is None:
            assessment = Assessment(user_id=user.id, opportunity_id=key)
            db.add(assessment)
        assessment.result = result
        assessment.updated_at = now()
        audit(db, user, "match.generated", {"opportunity": key})
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
        return {**result, "practice": career.practice_priorities(result["evidence"])}

    @api.get("/api/roadmaps")
    def plans(db: Session = Db, user: User = Student):
        return [plan_dict(db, plan) for plan in db.scalars(select(Roadmap).where(Roadmap.user_id == user.id).order_by(Roadmap.updated_at.desc()))]

    def fill_plan(db, plan, input, user, *, commit=True, difficulty=None):
        job_id = input.opportunity_id if "opportunity_id" in input.model_fields_set else plan.opportunity_id
        job = visible_job(db, job_id, user)[0] if job_id else None
        profile = profile_of(db, user).data
        role = input.role or (career.role_for_job(job.title) if job else None) or career.recommend(profile, [])[0]["id"]
        selected_role(role)
        requirements = job.requirements if job else None
        days = input.days or (plan.days if plan.weeks == input.weeks else None) or input.weeks * 7
        weeks = (days + 6) // 7
        if weeks > 12:
            raise HTTPException(422, "Choose a study plan up to 84 days.")
        plan.opportunity_id, plan.days = job_id, days
        plan.role, plan.weeks, plan.minutes, plan.style = role, weeks, input.minutes, input.style
        plan.updated_at = now()
        db.add(plan)
        db.flush()
        existing = {row.task_key: row for row in db.scalars(select(Task).where(Task.roadmap_id == plan.id))}
        for item in career.plan_tasks(role, profile, weeks, input.minutes, input.style, requirements, difficulty=difficulty):
            key = item["task_key"]
            row = existing.pop(key, None)
            if row:
                _, follow_up, tip = row.detail.partition("\nAssessment follow-up:")
                for name, val in item.items():
                    setattr(row, name, val)
                row.detail += follow_up + tip
            else:
                db.add(Task(roadmap_id=plan.id, **item))
        for row in existing.values():
            if row.done or row.notes:
                row.week = min(row.week, plan.weeks)
            else:
                db.delete(row)
        audit(db, user, "roadmap.generated", {"role": role})
        db.flush()
        if commit:
            db.commit()
        return plan_dict(db, plan)

    @api.post("/api/roadmaps", status_code=201)
    def create_plan(input: PlanInput, db: Session = Db, user: User = Student):
        return create_study_plan(input, db, user)

    def create_study_plan(input, db, user, *, commit=True, difficulty=None):
        plan = Roadmap(user_id=user.id)
        return fill_plan(db, plan, input, user, commit=commit, difficulty=difficulty)

    @api.put("/api/roadmaps/{key}")
    def regenerate(key: str, input: PlanInput, db: Session = Db, user: User = Student):
        plan = owned(db, Roadmap, key, user)
        return fill_plan(db, plan, input, user)

    @api.patch("/api/tasks/{key}")
    def update_task(key: str, input: TaskInput, db: Session = Db, user: User = Student):
        row = db.get(Task, key)
        if row is None:
            raise HTTPException(404, "This task could not be found.")
        owned(db, Roadmap, row.roadmap_id, user)
        for name, value in input.model_dump(exclude_none=True).items():
            setattr(row, name, value)
        db.commit()
        return record(row, "roadmap_id")

    @api.get("/api/applications")
    def applications(db: Session = Db, user: User = Student):
        return [app_dict(db, row) for row in db.scalars(select(Application).where(Application.user_id == user.id).order_by(Application.updated_at.desc()))]

    @api.get("/api/notifications")
    def notifications(db: Session = Db, user: User = Student):
        query = select(Application, Opportunity).join(Opportunity).where(Application.user_id == user.id)
        due = [item for app, job in db.execute(query) if (item := reminders.due_reminder(app, job))]
        return sorted(due, key=lambda item: (item["read"], item["due_on"], item["title"], item["id"]))

    @api.put("/api/notifications/{key}/read")
    def read_notification(key: str, input: ReminderRead, db: Session = Db, user: User = Student):
        app = owned(db, Application, key, user)
        reminder = reminders.due_reminder(app, db.get(Opportunity, app.opportunity_id))
        if reminder is None or reminder["key"] != input.key:
            raise HTTPException(409, "This reminder changed. Open notifications again to refresh it.")
        if not reminder["read"]:
            app.reminder_read_key = input.key
            db.commit()
        return {**reminder, "read": True}

    @api.put("/api/applications/{job_key}")
    def write_application(job_key: str, input: ApplicationInput, db: Session = Db, user: User = Student):
        return track_application(job_key, input, db, user)

    def track_application(job_key, input, db, user, *, commit=True):
        job, _ = visible_job(db, job_key, user)
        existing = db.scalar(select(Application).where(Application.opportunity_id == job_key, Application.user_id == user.id))
        row = existing or Application(user_id=user.id, opportunity_id=job_key)
        if not existing:
            db.add(row)
        old_stage = row.status
        if input.applied_on and input.applied_on > ist_today():
            raise HTTPException(422, "The date you applied cannot be in the future.")
        for name, value in input.model_dump(mode="json", exclude_unset=True).items():
            if value is not None or name in {"reminder_on", "assessment_on", "interview_on", "applied_on", "links"}:
                setattr(row, name, value)
        row.status = row.status or "Saved"
        if set(input.model_fields_set) & {"reminder_on", "assessment_on", "interview_on", "status"}:
            current = reminders.due_reminder(row, job)
            if current is None or not current["read"]:
                row.reminder_read_key = None
        row.updated_at = now()
        try:
            db.flush()
            if row.status != old_stage:
                db.add(ApplicationEvent(application_id=row.id, stage=row.status))
                audit(db, user, "application.stage_changed", {"opportunity": job_key, "stage": row.status})
            if commit:
                db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(409, "This application changed in another request. Refresh and try again.") from exc
        return app_dict(db, row)

    @api.get("/api/interviews")
    def interviews(db: Session = Db, user: User = Student):
        threads = {row.state["practice"]["id"]: row.id for row in db.scalars(select(ChatThread).where(ChatThread.user_id == user.id))
                   if row.state.get("practice", {}).get("kind") == "interview"}
        return [{**record(row, "user_id"), "thread_id": threads.get(row.id)} for row in db.scalars(
            select(Interview).where(Interview.user_id == user.id).order_by(Interview.created_at.desc()).limit(30))]

    @api.post("/api/interviews", status_code=201)
    def new_interview(input: InterviewStart, db: Session = Db, user: User = Student):
        row = Interview(user_id=user.id, topic=input.topic, questions=[coaching.question(input.topic, 0)])
        db.add(row)
        db.commit()
        return record(row, "user_id")

    @api.post("/api/interviews/{key}/answer")
    def answer_interview(key: str, input: InterviewAnswer, db: Session = Db, user: User = Student):
        row = owned(db, Interview, key, user)
        if input.index < len(row.answers) and row.answers[input.index]["answer"] == input.answer:
            return record(row, "user_id")
        if input.index != len(row.answers) or input.index >= len(row.questions):
            raise HTTPException(409, "Reload your practice session and try again.")
        if row.questions[0].get("ai"):
            raise HTTPException(409, "Continue this AI mock interview in chat.")
        feedback = coaching.feedback(input.answer, row.questions[input.index])
        row.answers = [*row.answers, dict(answer=input.answer, feedback=feedback)]
        if input.index == 0 and len(row.questions) == 1:
            second = coaching.question(row.topic, 1)
            if feedback["missing"]:
                second["prompt"] += f" In your answer, explain where {feedback['missing'][0]} fits."
            row.questions = [*row.questions, second]
        db.commit()
        return record(row, "user_id")

    @api.post("/api/coach")
    def coach(input: CoachInput, db: Session = Db, user: User = Student):
        if input.external_consent and not user.demo and not ai_rate.allow(user.id, settings.ai_limit):
            raise HTTPException(429, "External coaching reached its request limit.")
        if user.demo:
            input.external_consent = False
        credential = api.state.deepseek_keys.get(user.id) if input.external_consent else None
        if credential:
            profile = chat.limited_profile(profile_of(db, user).data)
            db.commit()
            result = coaching.connected_coach(credential, input, profile)
        else:
            result = coaching.coach(settings, input)
        audit(db, user, "coach.suggestion", {"provider": result["provider"], "tokens": result["tokens"], "cost": result["cost"]})
        db.commit()
        return result

    @api.get("/api/export")
    def export(db: Session = Db, user: User = Student):
        own_models = (Assessment, Interview, Audit)
        data = {model.__tablename__: [record(row, "user_id") for row in db.scalars(select(model).where(model.user_id == user.id))] for model in own_models}
        chats = [record(row, "user_id") for row in db.scalars(select(ChatThread).where(ChatThread.user_id == user.id)
                 .order_by(ChatThread.updated_at.desc()))]
        return {**data, "chat": chats[0]["state"] if chats else {}, "chats": chats, "account": public_user(user), "profile": get_profile(db, user), "resumes": list_resumes(db, user),
                "roadmaps": plans(db, user), "applications": applications(db, user)}

    @api.delete("/api/account")
    def delete_account(response: Response, db: Session = Db, user: User = Student):
        api.state.deepseek_keys.remove(user.id)
        db.delete(user)
        db.commit()
        response.delete_cookie("nexora_session")
        return {"ok": True}

    install_chat(api, engine=engine, settings=settings, Db=Db, Student=Student, profile_of=profile_of,
                 visible_job=visible_job, job_dict=job_dict, owned=owned, write_application=track_application,
                 create_plan=create_study_plan, refresh_lock=refresh_lock, save_profile=save_profile)
    return api


app = create_app()
