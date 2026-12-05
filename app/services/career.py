"""Local career catalog, matching and preparation rules."""
import re
from app.dates import ist_today


def skill_key(value):
    key = value.strip().casefold()
    return {"dsa": "data structures", "cpp": "c++", "js": "javascript", "ts": "typescript"}.get(key, key)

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
}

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


def assess(profile: dict, requirements: dict, *, location=None, employment=None, deadline=None, status="active", workplace=None):
    checks = []
    for field, label, requirement in (("graduation_year", "Graduation year", "years"), ("degree", "Degree", "degrees"), ("branch", "Branch", "branches")):
        options = requirements.get(requirement) or []
        if not options:
            continue
        value = profile.get(field)
        normalise = degree_key if field == "degree" else lambda text: str(text).strip().casefold()
        valid = value is not None and normalise(value) in {normalise(v) for v in options}
        state = "Unverified" if not value else ("Met" if valid else "Unmet")
        checks.append(dict(label=label, state=state, detail=f"Listing: {', '.join(map(str, options))}. Profile: {value or 'Not specified'}."))
    if requirements.get("experience_years") is not None:
        years = profile.get("experience_years")
        minimum = requirements["experience_years"]
        state = "Unverified" if years is None else ("Met" if years >= minimum else "Unmet")
        checks.append(dict(label="Experience", state=state, detail=f"Listing: {minimum} years. Profile: {years if years is not None else 'Not specified'}."))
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
            evidence.append(dict(skill=skill, requirement=group, state=state, detail=detail))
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


def plan_tasks(role: str, profile: dict, weeks: int, minutes: int, style: str, requirements: dict | None = None, *, difficulty=None):
    title, _, _, skills, _ = CATALOG[role]
    required = requirements if requirements and (requirements.get("required") or requirements.get("preferred")) else dict(required=skills[:3], preferred=skills[3:])
    evidence = assess(profile, required)["evidence"]
    gaps = sorted((row for row in evidence if row["state"] not in {"Demonstrated", "Assessment passed"}), key=lambda row: row["requirement"] != "required")
    topics = [row["skill"] for row in gaps] or skills[:2]
    challenge = {"beginner": "Start with one small worked example.", "intermediate": "Try it without notes and test a second case.",
                 "advanced": "Measure a trade-off and explain why your solution handles edge cases."}.get(difficulty, "")
    tasks = []
    for index, topic in enumerate(topics):
        label, link = RESOURCES.get(topic, ("MDN curriculum", "https://developer.mozilla.org/en-US/curriculum/"))
        reason = next((row["detail"] for row in gaps if row["skill"] == topic), "Deepen your existing evidence with a fresh example.")
        tasks.append(dict(task_key="study:" + topic, week=min(weeks, index + 1), title=f"Practice {topic}",
            detail=f"{reason} {EXERCISES.get(topic, 'Build one small example and explain how you know it works.')} " +
                ("Write a short explanation before coding." if style == "reading" else "Keep a short record of what you tried.") + (f" {challenge}" if challenge else ""),
            resource=dict(title=label, url=link), minutes=min(45, minutes)))
    tasks.extend([
        dict(task_key="project", week=max(1, weeks - 1), title="Work on a small project", detail=f"Combine {', '.join(topics[:2])} in a small project for {title.lower()}. Document the goal, your decisions, and how to reproduce the result.", resource=dict(title="GitHub README guidance", url="https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes"), minutes=min(90, minutes)),
        dict(task_key="checkpoint", week=max(1, weeks // 2), title="Check one priority skill",
             detail=f"Try a question about {topics[0]} without notes. Ask Nexora in chat to check this skill, then revisit any mistake.",
             resource=dict(title="Open AI chat", url="/workspace"), minutes=min(30, minutes)),
        dict(task_key="interview", week=weeks, title="Practise explaining a project", detail="Explain one project decision, one failure mode and one improvement. Record what you want to revisit.", resource=dict(title="Open practice interviews", url="/workspace/interview"), minutes=min(45, minutes)),
    ])
    return tasks
