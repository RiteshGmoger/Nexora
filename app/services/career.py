"""Local career catalog, matching and preparation rules."""
import re

from app.dates import ist_today
from app.services import practice


def skill_key(value):
    key = value.strip().casefold()
    return "data structures" if practice.check_topic(key) == "dsa" else {
        "cpp": "c++", "js": "javascript", "ts": "typescript"
    }.get(key, key)

CATALOG = {
    "software": ("Software engineering", "Design and ship reliable applications with a team.", ["programming", "building", "logic"], ["Python", "Git", "Data structures", "SQL"], "Explore frontend, backend, and systems tasks through a small product you can ship."),
    "backend": ("Backend development", "Build the APIs and databases that power apps.", ["programming", "building", "systems"], ["Python", "SQL", "Git", "FastAPI", "Docker"], "Build and test an API backed by a database."),
    "quant-dev": ("Quantitative development", "Build dependable systems for market data, research, and execution.", ["math", "programming", "finance"], ["C++", "Python", "Data structures", "Linux"], "Try a replayable market-data pipeline and measure its performance."),
    "quant-research": ("Quantitative research", "Form hypotheses and test them against financial and statistical data.", ["math", "research", "finance"], ["Python", "Probability", "Statistics", "Pandas"], "Investigate validation, leakage and the mathematics employers expect."),
    "data": ("Data science", "Use statistics and experiments to answer questions with data.", ["math", "research", "data"], ["Python", "SQL", "Statistics", "Pandas"], "Compare analytics roles with model-heavy data science roles."),
    "ml": ("AI and machine learning", "Train, evaluate, and deploy models for practical problems.", ["math", "programming", "data", "research"], ["Python", "Statistics", "Machine learning", "PyTorch"], "Explore evaluation and deployment alongside model development."),
    "security": ("Cybersecurity", "Help teams protect systems, investigate incidents and manage risk.", ["security", "logic", "systems"], ["Linux", "Networking", "Python", "Security"], "Compare defensive operations, security engineering and governance."),
    "cloud": ("Cloud engineering", "Automate infrastructure and operate reliable services.", ["building", "systems", "logic"], ["Linux", "Docker", "Networking", "Git"], "Explore cloud fundamentals, CI workflows, monitoring and reliability."),
    "fintech": ("Financial technology", "Build products that move money and support financial decisions.", ["building", "finance", "data"], ["SQL", "Python", "Git", "Statistics"], "Investigate payments, risk, compliance and data systems."),
    "research": ("Research and development", "Test new ideas, design experiments and communicate results.", ["research", "math", "logic"], ["Python", "Statistics", "Git", "Experiment design"], "Read a recent paper, then reproduce one result and record what you learned."),
}

SKILLS = tuple(dict.fromkeys([skill for role in CATALOG.values() for skill in role[3]] + [
    "Java", "JavaScript", "TypeScript", "React", "FastAPI", "AWS", "Kubernetes", "Rust", "Go",
    "PostgreSQL", "NumPy", "Figma", "Excel", "GraphQL", "HTML", "CSS",
]))

RESOURCES = {
    "Python": ("Python tutorial", "https://docs.python.org/3/tutorial/"),
    "Git": ("Pro Git", "https://git-scm.com/book/en/v2"),
    "SQL": ("PostgreSQL SQL tutorial", "https://www.postgresql.org/docs/current/tutorial-sql.html"),
    "C++": ("C++ reference", "https://en.cppreference.com/w/"),
    "Data structures": ("Princeton Algorithms", "https://algs4.cs.princeton.edu/home/"),
    "Statistics": ("OpenStax introductory statistics", "https://openstax.org/details/books/introductory-statistics"),
    "Probability": ("MIT probability and statistics", "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/"),
    "Docker": ("Docker getting started", "https://docs.docker.com/get-started/"),
    "Pandas": ("pandas getting started", "https://pandas.pydata.org/docs/getting_started/"),
    "Machine learning": ("Machine Learning Crash Course", "https://developers.google.com/machine-learning/crash-course"),
    "Kubernetes": ("Kubernetes basics", "https://kubernetes.io/docs/tutorials/kubernetes-basics/"),
}

EXERCISES = {
    "Python": "Read a CSV, validate each row and print a summary. Test one invalid input.",
    "Git": "Create a branch, open a change for review and practice resolving a merge conflict.",
    "SQL": "Join two small tables, group the results and explain how duplicate rows change the answer.",
    "C++": "Implement a bounded queue and add tests for empty and full states.",
    "Data structures": "Solve a frequency-count problem with a hash map. Explain time and space complexity.",
    "Statistics": "Compare two samples and describe uncertainty around their estimated means.",
    "Probability": "Derive a conditional probability, then validate it by simulation.",
    "Docker": "Containerize a small API, add a health check and reproduce the build from scratch.",
    "Kubernetes": "Deploy a small service, check its rollout and record how you recovered from a failed update.",
}

RESOURCES = {skill_key(skill): resource for skill, resource in RESOURCES.items()}
EXERCISES = {skill_key(skill): exercise for skill, exercise in EXERCISES.items()}
DEFAULT_EXERCISE = "Build one small example and explain how you know it works."

QUALIFICATIONS = {
    "quant-research": "Strong probability, statistics and research evidence. Some employers request postgraduate study.",
    "quant-dev": "A computing, engineering or mathematics background and strong systems programming are often relevant.",
    "research": "The required degree varies with the discipline and research responsibilities.",
    "data": "Coursework in statistics, mathematics or computing and a reproducible data project are useful.",
}


def detected_skills(text: str):
    return [s for s in SKILLS if re.search(rf"(?<![\w+]){re.escape(s)}(?![\w+])", text, re.I)]


def recommend(profile: dict, interests: list[str]):
    aliases = {"mathematics": "math", "maths": "math", "coding": "programming", "finance and markets": "finance"}
    selected = {aliases.get(value.strip().casefold(), value.strip().casefold())
                for value in [*interests, *profile.get("interests", [])]}
    known = {s["name"].casefold() for s in profile.get("skills", [])}
    results = []
    for key, (title, description, tags, skills, explore) in CATALOG.items():
        shared = sorted(selected.intersection(tags))
        evidence = [s for s in skills if s.casefold() in known]
        reasons = (["Interests: " + ", ".join(shared)] if shared else []) + (["Profile skills: " + ", ".join(evidence)] if evidence else [])
        results.append((len(shared) * 3 + len(evidence), dict(id=key, title=title, description=description,
            skills=skills, qualifications=QUALIFICATIONS.get(key, "Foundational coursework and relevant project evidence can help. Review each employer's requirements."),
            explore=explore, reasons=reasons or ["An option to explore while you build your profile."])))
    return [row for _, row in sorted(results, key=lambda item: -item[0])]



def role_for_job(title):
    for pattern, role in (
        (r"(?:quant|trader).*(?:developer|engineer)|(?:developer|engineer).*quant", "quant-dev"),
        (r"quant|trader", "quant-research"), (r"back.?end|platform engineer", "backend"),
        (r"machine learning|\bai\b", "ml"), (r"data scientist|data science|data analyst", "data"),
        (r"security", "security"), (r"cloud|devops", "cloud"), (r"research", "research"),
        (r"software|developer|front.?end", "software"),
    ):
        if re.search(pattern, title, re.I):
            return role
    return None

def degree_key(value):
    text = re.sub(r"[^a-z]", "", str(value).casefold())
    equivalents = {"bacheloroftechnology": "btech", "bachelorofengineering": "be",
                   "bachelorofcomputerapplications": "bca", "masterofcomputerapplications": "mca"}
    return equivalents.get(text, text)


def branch_key(value):
    text = re.sub(r"[^a-z]", "", str(value).casefold())
    return {"cse": "computerscience", "computerscienceandengineering": "computerscience",
            "it": "informationtechnology"}.get(text, text)


def assess(profile: dict, requirements: dict, *, location=None, employment=None, deadline=None, status="active", workplace=None):
    checks = []
    for field, label, requirement, normalise in (
        ("graduation_year", "Graduation year", "years", str),
        ("degree", "Degree", "degrees", degree_key),
        ("branch", "Branch", "branches", branch_key),
    ):
        options = requirements.get(requirement) or []
        if not options:
            continue
        value = profile.get(field)
        valid = value is not None and normalise(value) in {normalise(v) for v in options}
        state = "Unverified" if not value else ("Met" if valid else "Unmet")
        checks.append(dict(label=label, state=state, detail=f"Listing: {', '.join(map(str, options))}. Profile: {value or 'Not specified'}."))
    if requirements.get("experience_years") is not None:
        years = profile.get("experience_years")
        minimum = requirements["experience_years"]
        state = "Met" if minimum == 0 else ("Unverified" if years is None else ("Met" if years >= minimum else "Unmet"))
        detail = ("The listing says no prior experience is required." if minimum == 0
                  else f"Listing: {minimum} years. Profile: {years if years is not None else 'Not specified'}.")
        checks.append(dict(label="Experience", state=state, detail=detail))
    for requirement in ("work_authorisation", "location_requirement"):
        if detail := requirements.get(requirement):
            checks.append(dict(label=requirement.replace("_", " ").capitalize(), state="Unverified", detail=detail))
    for qualification in requirements.get("qualifications", []):
        checks.append(dict(label="Qualification", state="Unverified", detail=qualification))
    evidence = []
    score = total = 0.0
    student = {skill_key(row["name"]): row for row in profile.get("skills", [])}
    assessed = {skill_key(item) for item in profile.get("assessed_skills", [])}
    seen = set()
    for group, weight in (("required", 2), ("preferred", 1)):
        for skill in requirements.get(group, []):
            key = skill_key(skill)
            if key in seen:
                continue
            seen.add(key)
            row = student.get(key)
            total += weight
            if key in assessed:
                score += weight
                state, detail = "Assessment passed", "Passed a short Nexora question on this topic."
            elif row and row.get("evidence"):
                score += weight
                state, detail = "Demonstrated", row["evidence"]
            elif row:
                score += weight / 2
                state, detail = "Declared", "Add a project, exercise or experience that demonstrates this skill."
            else:
                state, detail = "Missing evidence", "This skill has no entry in your confirmed profile."
            evidence.append(dict(skill=skill, requirement=group, state=state, detail=detail,
                                 resume_supported=bool(row and row.get("resume_supported"))))
    reasons = []
    for value, preference, label in ((location, profile.get("preferred_location"), "Location"), (employment, profile.get("employment"), "Employment type"), (workplace, profile.get("preferred_workplace"), "Work arrangement")):
        if value and preference:
            matches = preference.casefold() in value.casefold()
            reasons.append(f"{label}: {value} {'matches' if matches else 'differs from'} your preference for {preference}.")
    if any(row["state"] == "Demonstrated" for row in evidence):
        reasons.append("Your profile includes student-reported examples for some listed skills.")
    unavailable = status != "active" or (deadline and deadline < ist_today().isoformat())
    eligibility = "Listing closed" if unavailable else (
        "Requirements unmet" if any(c["state"] == "Unmet" for c in checks)
        else "Needs verification" if not checks or any(c["state"] == "Unverified" for c in checks)
        else "Listed requirements met")
    return dict(eligibility=eligibility, checks=checks, evidence=evidence, compatibility=round(100 * score / total) if total else None, reasons=reasons)


def practice_priorities(evidence):
    return [dict(skill=row["skill"], requirement=row["requirement"], reason=row["detail"],
                 task=EXERCISES.get(skill_key(row["skill"]), DEFAULT_EXERCISE))
            for row in evidence if row["state"] in {"Declared", "Missing evidence"}]


def plan_tasks(role: str, profile: dict, weeks: int, minutes: int, style: str, requirements: dict | None = None, *, difficulty=None):
    title, _, _, skills, _ = CATALOG[role]
    # None is a career plan. An empty mapping is a job with no parsed skills.
    target = requirements if requirements is not None else dict(required=skills[:3], preferred=skills[3:])
    evidence = assess(profile, target)["evidence"]
    priorities = practice_priorities(evidence)
    if not priorities:
        topics = [row["skill"] for row in evidence] or skills
        reason = ("Strengthen your example for this skill." if evidence else
                  "Suggested role practice. Nexora found no skills to compare in this listing.")
        priorities = [dict(skill=topic, reason=reason, task=EXERCISES.get(skill_key(topic), DEFAULT_EXERCISE))
                      for topic in topics[:2]]
    topics = [row["skill"] for row in priorities]
    challenge = {"beginner": "Start with one small worked example.", "intermediate": "Try it without notes and test a second case.",
                 "advanced": "Measure a trade-off and explain why your solution handles edge cases."}.get(difficulty, "")
    tasks = []
    for index, row in enumerate(priorities):
        topic = row["skill"]
        resource = RESOURCES.get(skill_key(topic))
        tasks.append(dict(task_key="study:" + topic, week=min(weeks, index + 1), title=f"Practice {topic}",
            detail=f"{row['reason']} {row['task']} " +
                ("Write a short explanation before coding." if style == "reading" else "Keep a short record of what you tried.") + (f" {challenge}" if challenge else ""),
            resource=dict(title=resource[0], url=resource[1]) if resource else {}, minutes=min(45, minutes)))
    quick_check = next(((index, topic) for index, topic in enumerate(topics)
                        if practice.check_topic(topic) in practice.CHECKS), None)
    if quick_check:
        index, topic = quick_check
        checkpoint = dict(task_key="checkpoint:" + skill_key(topic), week=min(weeks, index + 1), title=f"Check {topic}",
                          detail="Try one short question without notes. Use the feedback to decide what to practise next.",
                          resource=dict(title=f"Start {topic} check", url="/workspace", prompt=f"Check my {topic}"))
    else:
        checkpoint = dict(task_key="checkpoint:" + skill_key(topics[0]), week=1, title=f"Review your {topics[0]} practice",
                          detail="Rerun your example with another input. Write down what worked and what you would change.",
                          resource={})
    tasks.extend([
        dict(task_key="project", week=max(min(weeks, len(topics[:2])), weeks - 1), title="Work on a small project", detail=f"Use {' and '.join(topics[:2])} in a small project for {title.lower()}. Document the goal, your decisions, and how to reproduce the result.", resource=dict(title="GitHub README guidance", url="https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes"), minutes=min(90, minutes)),
        dict(**checkpoint, minutes=min(30, minutes)),
        dict(task_key="interview", week=weeks, title="Practise explaining a project", detail="Explain one project decision, one failure mode and one improvement. Record what you want to revisit.", resource=dict(title="Open practice interviews", url="/workspace/interview"), minutes=min(45, minutes)),
    ])
    return tasks
