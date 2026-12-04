"""Initialize synthetic templates and allocate private demo workspaces."""
import argparse
import hashlib
from datetime import date, timedelta

from sqlalchemy import delete, func, select

from app.config import Settings
from app.db.engine import make_engine, migrate
from app.db.models import (
    Application, ApplicationEvent, Assessment, Audit, ChatWorkspace, Interview, Opportunity,
    Profile, Resume, Roadmap, SessionToken, Source, Task, User, Base, new_id,
)
from app.schemas import ProfileData
from app.security import password_hash
from app.services.career import assess, plan_tasks
from app.services.coaching import feedback, question
from app.services.resumes import example_docx, extract

DEMO_PASSWORD = "Nexora-local-demo-2026"
PERSONAS = {
    "arjun": ("Arjun Vale", "Software engineering", "Projects and an active application pipeline"),
    "mira": ("Mira Rowan", "Beginner", "Education only, ready for a first career plan"),
    "elliot": ("Elliot Cove", "Exploring", "Several interests, with no career goal selected"),
    "imani": ("Imani Vale", "Quantitative development", "Math, C++ and market-data projects"),
    "leo": ("Leo Moss", "Incomplete profile", "Missing graduation and project evidence"),
}

DEMO_JOBS = (
    ("orbit-swe", "Orbit Labs", "Software Engineering Intern", "Remote", "Remote", "Engineering",
     {"years": [2027, 2028], "degrees": ["B.Tech", "B.Sc"], "required": ["Python", "Git", "Data structures"], "preferred": ["SQL"]},
     "Build and test tools for the Orbit Labs developer platform. You’ll ship a small feature, review code with a mentor and improve a service used by the engineering team."),
    ("folio-data", "Folio Systems", "Data Science Intern", "Bengaluru, India", "Hybrid", "Data",
     {"years": [2027], "required": ["Python", "Statistics", "SQL"], "preferred": ["Pandas"]},
     "Create reproducible notebooks, evaluate experiment results and explain findings to product teams."),
    ("meridian-quant", "Meridian Research", "Quantitative Developer Intern", "Mumbai, India", "On-site", "Quantitative",
     {"years": [2027, 2028], "required": ["C++", "Python", "Data structures"], "preferred": ["Linux"]},
     "Build a market-data replay and test edge cases in a synthetic trading environment."),
    ("prism-cloud", "Prism Cloud", "Junior Cloud Engineer", "Remote", "Remote", "Infrastructure",
     {"experience_years": 0, "required": ["Linux", "Docker", "Git"], "preferred": ["Python"]},
     "Automate local environments, add health checks and maintain infrastructure documentation."),
)


def demo_email(key):
    return f"{key}@demo.nexora.invalid"


def day(offset):
    return (date.today() + timedelta(days=offset)).isoformat()


def seed(db):
    if db.get(Source, "synthetic") is None:
        db.add(Source(id="synthetic", label="Nexora synthetic examples", demo=True))
        db.flush()
    for eid, company, title, location, workplace, category, requirements, description in DEMO_JOBS:
        existing = db.get(Opportunity, eid)
        if existing is None:
            db.add(Opportunity(id=eid, source_id="synthetic", external_id=eid, url_key=hashlib.sha256(eid.encode()).hexdigest(),
                company=company, title=title, location=location, workplace=workplace, category=category, requirements=requirements,
                description=description, employment="Internship" if title.endswith("Intern") else "Full-time", deadline=day(24)))
        elif existing.source_id == "synthetic" and existing.deadline and existing.deadline < day(0):
            existing.deadline = day(24)
    db.flush()
    for key, (name, _, _) in PERSONAS.items():
        existing = db.scalar(select(User).where(User.email == demo_email(key)))
        if existing is not None:
            if not (existing.demo and existing.template):
                raise RuntimeError("A demo identifier is already in use.")
            continue
        user = User(email=demo_email(key), name=name, demo=True, template=True, password=password_hash(DEMO_PASSWORD))
        db.add(user)
        db.flush()
        props = ProfileData(name=name).model_dump()
        if key != "leo":
            props.update(university="Aurora Institute", degree="B.Tech", branch="Computer Science", graduation_year=2027, academic_year=3)
        if key == "mira":
            props.update(academic_year=1, graduation_year=2029, interests=["building"])
        if key == "elliot":
            props.update(interests=["research", "data", "math"])
        if key == "leo":
            props.update(interests=["programming"], skills=[{"name": "Python", "evidence": ""}])
        if key == "arjun":
            contents = example_docx(name)
            draft = extract("Arjun-Vale.docx", contents, "local")
            props.update(draft, target="software", preferred_location="Remote", employment="Internship",
                         interests=["programming", "building"], industries=["Developer tools"])
            draft["skills"].append(dict(name="React", evidence=""))
            db.add(Resume(user_id=user.id, filename="Arjun-Vale.docx", sha256=hashlib.sha256(contents).hexdigest(), version=1,
                status="confirmed", content=contents, extracted=draft))
        if key == "imani":
            props.update(target="quant-dev", interests=["math", "finance", "programming"], graduation_year=2028,
                         projects=["Wrote a replay tool for synthetic market ticks."],
                         skills=[dict(name="C++", evidence="Market-data replay and timing measurements."),
                                 dict(name="Python", evidence="Notebook for lag and throughput comparisons."),
                                 dict(name="Probability", evidence="")])
        db.add(Profile(user_id=user.id, data=props, onboarding_done=key in {"arjun", "imani"}))
        if key == "arjun":
            add_demo_activity(db, user, props)
    coverage(db)
    db.commit()


def add_demo_activity(db, user, props):
    plan = Roadmap(user_id=user.id, role="software", weeks=4, minutes=35, style="hands-on")
    db.add(plan)
    db.flush()
    tasks = plan_tasks("software", props, 4, 35, "hands-on")
    for index, row in enumerate(tasks):
        db.add(Task(roadmap_id=plan.id, **row, done=index == 0, notes="Saved an example and tested the empty input." if index == 0 else ""))
    for job_id, stage in [("orbit-swe", "Preparing"), ("folio-data", "Saved"), ("prism-cloud", "Applied")]:
        application = Application(user_id=user.id, opportunity_id=job_id, status=stage, reminder_on=day(0 if job_id == "orbit-swe" else 2),
            notes="Review the job description and choose one project example.", checklist=["Resume reviewed", "Portfolio link checked"])
        db.add(application)
        db.flush()
        for state in dict.fromkeys(["Saved", stage]):
            db.add(ApplicationEvent(application_id=application.id, stage=state))
    job = db.get(Opportunity, "orbit-swe")
    db.add(Assessment(user_id=user.id, opportunity_id=job.id, result=assess(props, job.requirements, location=job.location, employment=job.employment)))
    first = question("DSA", 0)
    answer = "Use a hash set to detect a duplicate in linear time and explain space complexity."
    db.add(Interview(user_id=user.id, topic="DSA", questions=[first, question("DSA", 1)],
                     answers=[dict(answer=answer, feedback=feedback(answer, first))]))
    db.add(Audit(user_id=user.id, action="resume.confirmed", detail={"version": 1}))


def copy_workspace(db, key):
    template = db.scalar(select(User).where(User.email == demo_email(key), User.demo.is_(True), User.template.is_(True)))
    if template is None:
        return None
    user = User(email=f"{new_id()}@session.nexora.invalid", name=template.name, demo=True, password=template.password)
    db.add(user)
    db.flush()
    original = db.get(Profile, template.id)
    db.add(Profile(user_id=user.id, data=original.data, onboarding_done=original.onboarding_done))
    if key == "arjun":
        old = db.scalar(select(Resume).where(Resume.user_id == template.id))
        db.add(Resume(user_id=user.id, filename=old.filename, sha256=old.sha256, version=1, status=old.status,
                      content=old.content, extracted=old.extracted))
        add_demo_activity(db, user, original.data)
    return user


def coverage(db):
    users = select(User.id).where(User.demo.is_(True), User.template.is_(True))
    demo_jobs = select(Opportunity.id).where(Opportunity.source_id == "synthetic")
    checks = {
        User: db.scalar(select(func.count()).select_from(users.subquery())),
        Source: db.scalar(select(func.count()).where(Source.id == "synthetic", Source.demo.is_(True))),
        Opportunity: db.scalar(select(func.count()).select_from(demo_jobs.subquery())),
        Task: db.scalar(select(func.count()).where(Task.roadmap_id.in_(select(Roadmap.id).where(Roadmap.user_id.in_(users))))),
        ApplicationEvent: db.scalar(select(func.count()).where(ApplicationEvent.application_id.in_(select(Application.id).where(Application.user_id.in_(users))))),
    }
    for model in (Profile, Resume, Assessment, Roadmap, Application, Interview, Audit):
        checks[model] = db.scalar(select(func.count()).where(model.user_id.in_(users)))
    missing = {table.name for table in Base.metadata.tables.values()} - {model.__tablename__ for model in checks} - {SessionToken.__tablename__, ChatWorkspace.__tablename__}
    if missing or not all(checks.values()):
        raise RuntimeError(f"Demo coverage check failed: {missing or [m.__tablename__ for m, n in checks.items() if not n]}")
    return {model.__tablename__: count for model, count in checks.items()}


def reset_demo(db):
    db.execute(delete(User).where(User.demo.is_(True)))
    db.execute(delete(Opportunity).where(Opportunity.source_id.in_(select(Source.id).where(Source.demo.is_(True)))))
    db.execute(delete(Source).where(Source.demo.is_(True)))
    seed(db)


def run():
    from sqlalchemy.orm import Session

    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true", help="Remove only marked demo workspaces, then reseed.")
    parser.add_argument("--confirm-demo-only", action="store_true")
    args = parser.parse_args()
    settings = Settings()
    if not settings.demo_enabled:
        parser.error("Demo mode is disabled.")
    if args.reset and not args.confirm_demo_only:
        parser.error("--reset requires --confirm-demo-only.")
    engine = make_engine(settings.database_url)
    migrate(engine)
    with Session(engine) as db:
        if args.reset:
            reset_demo(db)
        else:
            seed(db)
        for name, count in sorted(coverage(db).items()):
            print(f"{name}: {count} linked demo records")
        print("sessions: created only on sign-in")


if __name__ == "__main__":
    run()
