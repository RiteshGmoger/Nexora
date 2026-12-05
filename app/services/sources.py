"""Read-only Greenhouse endpoint adapter. Based on Freehire's public board contract."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import re
from datetime import date, datetime, timedelta
from html import unescape
from html.parser import HTMLParser
from urllib.parse import parse_qsl, quote, urlencode, urlsplit

import httpx
from sqlalchemy import select

from app.dates import ist_today
from app.db.models import Opportunity, Source, now
from app.services.career import detected_skills

BASE = "https://boards-api.greenhouse.io/v1/boards"
ENDPOINTS = {"greenhouse": BASE, "lever": "https://api.lever.co/v0/postings",
             "ashby": "https://api.ashbyhq.com/posting-api/job-board"}
LABELS = {"greenhouse": "Greenhouse", "lever": "Lever", "ashby": "Ashby"}
MAX_BOARD_BYTES = 16 * 1024 * 1024

# Display labels for JobSpy's JobType vocabulary. Unknown source values retain their wording.
EMPLOYMENT_LABELS = {
    "fulltime": "Full-time",
    "parttime": "Part-time",
    "contract": "Contract",
    "temporary": "Temporary",
    "internship": "Internship",
    "perdiem": "Per diem",
    "other": "Other",
    "volunteer": "Volunteer",
}


def employment_label(value):
    cleaned = (value or "").strip()
    key = re.sub(r"[\s_-]+", "", cleaned.casefold())
    if key.startswith("fulltime") or key == "permanent":
        return "Full-time"
    if re.search(r"\bintern(?:ship)?\b|\bco[ -]?op\b", cleaned, re.I):
        return "Internship"
    if key in {"fixedterm", "shortterm"}:
        return "Temporary"
    return EMPLOYMENT_LABELS.get(key, cleaned[:50] or None)


def job_type(value, title):
    return employment_label(value) or (
        "Internship" if re.search(r"\bintern(?:ship)?\b|\bco[ -]?op\b", title, re.I) else None
    )


def workplace_label(value):
    if isinstance(value, str):
        return next((label for label in ("Hybrid", "Remote", "On-site")
                     if re.search(rf"\b{label.replace('-', '[- ]?')}\b", value, re.I)), None)
    return None


class Description(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.ignored = False

    def handle_starttag(self, tag, _):
        if tag in {"script", "style"}:
            self.ignored = True
        if tag in {"br", "p", "div", "li", "h1", "h2", "h3", "strong"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.ignored = False
        if tag in {"p", "div", "li", "h1", "h2", "h3"}:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.ignored:
            self.parts.append(data)


def plain(value):
    parser = Description()
    parser.feed(unescape(str(value or ""))[:100000])
    return "\n".join(line.strip() for line in "".join(parser.parts).splitlines() if line.strip())[:60000]


def safe_url(value):
    if not isinstance(value, str) or any(ord(c) < 33 for c in value):
        return None
    try:
        p = urlsplit(value)
        return value if p.scheme == "https" and p.hostname and not p.username and not p.password else None
    except ValueError:
        return None


def url_key(url: str):
    p = urlsplit(url)
    params = sorted((key, value) for key, value in parse_qsl(p.query)
                    if not key.lower().startswith("utm_") and key.lower() not in {"gh_src", "source", "ref"})
    return hashlib.sha256((p.hostname.lower() + p.path.rstrip("/") + "?" + urlencode(params)).encode()).hexdigest()


def requirements_from_sections(text):
    required, preferred = [], []
    target = None
    for line in text.splitlines():
        header = re.sub(r"[^a-z ]", "", line.lower()).strip()
        if header in {"requirements", "minimum qualifications", "required qualifications", "what youll need", "what you bring", "required skills", "what you need to succeed"}:
            target = required
        elif header in {"preferred qualifications", "preferred skills", "nice to have", "bonus points"}:
            target = preferred
        elif header in {"benefits", "compensation", "responsibilities", "about us", "about the role", "what youll do"}:
            target = None
        elif target is not None:
            target.extend(skill for skill in detected_skills(line) if skill not in target)
    requirements = {"required": required, "preferred": [s for s in preferred if s not in required]}
    for line in text.splitlines():
        years = re.search(r"\b(?:class of|graduat(?:e|ing|ion(?: year)?)\s+(?:in|by|of))\s+(20[2-9]\d)(?![\d-])(?:\s*(?:,|or|and|/)\s*(20[2-9]\d))?\b", line, re.I)
        if years and not re.search(r"\b(?:by|before|after|between|from)\b", line, re.I):
            requirements.setdefault("years", []).extend(int(year) for year in years.groups() if year)
        if re.search(r"\bno (?:prior |previous )?(?:work )?experience (?:is )?(?:required|necessary)\b", line, re.I):
            requirements.setdefault("experience_years", 0)
        elif minimum := re.search(r"\b(?:at least|minimum(?: of)?)\s+(\d{1,2})\+?\s+years? (?:of )?.{0,25}\bexperience\b", line, re.I):
            requirements["experience_years"] = max(requirements.get("experience_years", 0), int(minimum[1]))
        if re.search(r"\bmust (?:already )?be (?:legally )?(?:authori[sz]ed|eligible) to work\b", line, re.I):
            requirements.setdefault("work_authorisation", line[:350])
        if re.search(r"\b(?:must be based in|must reside in|must be located in)\b", line, re.I):
            requirements.setdefault("location_requirement", line[:350])
    if "years" in requirements:
        requirements["years"] = sorted(set(requirements["years"]))
    return requirements


def configured_boards(raw):
    for pair in raw.split(","):
        slug, sep, label = pair.strip().partition("=")
        if sep and label.strip() and re.fullmatch("[a-z0-9_-]{1,65}", slug):
            yield slug, label.strip()[:160]


def targets_for(settings):
    return list(dict.fromkeys((provider, slug, company)
            for provider, raw in (("greenhouse", settings.boards), ("lever", settings.lever_boards), ("ashby", settings.ashby_boards))
            for slug, company in configured_boards(raw)))


def stale_targets(db, targets, minutes):
    cutoff = now() - timedelta(minutes=max(1, minutes))
    return [(provider, slug, company) for provider, slug, company in targets
            if (source := db.get(Source, f"{provider}:{slug}")) is None or not source.last_attempt or source.last_attempt < cutoff]


def fetch_board(url):
    error = None
    if url.startswith(ENDPOINTS["lever"] + "/"):
        params, object_key = {"mode": "json"}, None
    elif url.startswith(ENDPOINTS["ashby"] + "/"):
        params, object_key = {"includeCompensation": "true"}, "jobs"
    else:
        params, object_key = {"content": "true", "pay_transparency": "true"}, "jobs"
    for _ in range(2):
        try:
            with httpx.Client(timeout=5.0, follow_redirects=False) as client:
                with client.stream("GET", url, params=params) as response:
                    response.raise_for_status()
                    data = bytearray()
                    for chunk in response.iter_bytes():
                        data.extend(chunk)
                        if len(data) > MAX_BOARD_BYTES:
                            raise ValueError("Board response exceeds size limit.")
            body = json.loads(data)
            rows = body.get(object_key) if object_key and isinstance(body, dict) else body
            if not isinstance(rows, list):
                raise ValueError("Board response is missing a job list.")
            return rows
        except (httpx.RequestError, ValueError) as exc:
            error = exc
        except httpx.HTTPStatusError as exc:
            error = exc
            if exc.response.status_code < 500 and exc.response.status_code != 429:
                break
    if isinstance(error, ValueError):
        raise ValueError(str(error)) from error
    raise ValueError(f"Board temporarily unavailable ({type(error).__name__}).") from error


def map_posting(job):
    if not isinstance(job, dict):
        raise ValueError("Invalid job record.")
    external = job.get("id")
    title = job.get("title")
    url = safe_url(job.get("absolute_url"))
    if external is None or not isinstance(title, str) or not title.strip() or not url:
        raise ValueError("Job record lacks its required source fields.")
    text = plain(job.get("content"))
    if isinstance(job.get("location"), dict):
        location = str(job["location"].get("name") or "")[:230] or None
    else:
        location = None
    employment = deadline = workplace = None
    requirements = requirements_from_sections(text)
    for field in (job.get("metadata") or []):
        if not isinstance(field, dict):
            continue
        name, value = str(field.get("name")).casefold().strip(), field.get("value")
        if name == "employment type" and isinstance(value, str):
            employment = employment_label(value)
        elif name in {"workplace type", "work arrangement", "work location type"}:
            workplace = workplace_label(value)
        elif name in {"application deadline", "apply by"} and isinstance(value, str):
            try:
                deadline = date.fromisoformat(value).isoformat()
            except ValueError:
                pass
        elif name in {"eligible graduation years", "eligible graduation year", "graduation year eligibility"}:
            parts = value if isinstance(value, list) else str(value).split(",")
            if parts and all(re.fullmatch(r"20[2-9]\d", str(part).strip()) for part in parts):
                requirements["years"] = sorted({int(part) for part in parts})
        elif name in {"eligible degrees", "eligible degree programmes", "eligible degree programs", "eligible branches", "eligible majors"}:
            parts = value if isinstance(value, list) else value.split(",") if isinstance(value, str) else []
            if parts and all(isinstance(part, str) and part.strip() for part in parts):
                requirements["branches" if name in {"eligible branches", "eligible majors"} else "degrees"] = [part.strip()[:80] for part in parts][:15]
        elif name in {"minimum experience years", "minimum years of experience"}:
            if value is not None and re.fullmatch(r"\d{1,2}(?:\.\d)?", str(value)):
                requirements["experience_years"] = float(value)

    employment = job_type(employment, title)
    workplace = workplace or workplace_label(location)
    departments = job.get("departments") or []
    category = next((str(d["name"])[:100] for d in departments if isinstance(d, dict) and d.get("name")), None)
    salary = currency = None
    for entry in (job.get("pay_input_ranges") or []):
        if isinstance(entry, dict) and all(entry.get(k) is not None for k in ("min_cents", "max_cents", "currency_type", "title")):
            if isinstance(entry["min_cents"], int) and isinstance(entry["max_cents"], int) and re.search(r"hour|annual|year|monthly|stipend", str(entry["title"]), re.I):
                currency = str(entry["currency_type"])[:8]
                salary = f"{currency} {entry['min_cents'] / 100:,.2f} – {entry['max_cents'] / 100:,.2f} ({plain(entry['title'])})"
                break
    return dict(external_id=str(external)[:100], title=title.strip()[:230], url=url, url_key=url_key(url),
                location=location, employment=employment, workplace=workplace, category=category,
                description=text, requirements=requirements, salary=salary, currency=currency, deadline=deadline,
                published=job.get("first_published")[:30] if isinstance(job.get("first_published"), str) else None)


def clipped(value, limit):
    return (value.strip()[:limit] or None) if isinstance(value, str) else None


def parse_timestamp(value):
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value).isoformat()[:30]
        except ValueError:
            pass
    return None


def pay_range(currency, lower, upper, interval):
    if (isinstance(currency, str) and re.fullmatch(r"[A-Z]{3}", currency)
            and type(lower) in (float, int) and type(upper) in (float, int)
            and 0 <= lower <= upper <= 10**10 and interval):
        return f"{currency} {lower:,.2f} – {upper:,.2f} ({interval})", currency
    return None, None


def map_extra(provider, job):
    if not isinstance(job, dict):
        raise ValueError("Invalid job record.")
    if provider == "lever":
        extra = job.get("categories") or {}
        locations = extra.get("allLocations") or [extra.get("location")]
        sections = job.get("lists") or []
        text = "\n".join(filter(None, [job.get("descriptionPlain"), *[
            f"{item.get('text', '')}\n{plain(item.get('content'))}" for item in sections if isinstance(item, dict)
        ], job.get("additionalPlain")]))
        original, apply = safe_url(job.get("hostedUrl")), safe_url(job.get("applyUrl"))
        reported = job.get("salaryRange") or {}
        salary, currency = pay_range(reported.get("currency"), reported.get("min"), reported.get("max"), clipped(reported.get("interval"), 40))
        title, external = clipped(job.get("text"), 230), job.get("id")
        country, employment = clipped(job.get("country"), 60), extra.get("commitment")
        category, published = extra.get("department") or extra.get("team"), None
    else:
        locations = [job.get("location"), *(place.get("location") for place in (job.get("secondaryLocations") or []) if isinstance(place, dict))]
        address = (job.get("address") or {}).get("postalAddress") or {}
        country, employment = clipped(address.get("addressCountry"), 60), job.get("employmentType")
        text = job.get("descriptionPlain") or plain(job.get("descriptionHtml"))
        original, apply = safe_url(job.get("jobUrl")), safe_url(job.get("applyUrl"))
        title = clipped(job.get("title"), 230)
        external = job.get("id") or (urlsplit(original).path.rstrip("/").split("/")[-1] if original else None)
        category, published = job.get("department") or job.get("team"), parse_timestamp(job.get("publishedAt"))
        compensation = job.get("compensation") or {}
        salary, currency = clipped(compensation.get("scrapeableCompensationSalarySummary") or compensation.get("compensationTierSummary"), 400), None
        currencies = {component["currencyCode"] for tier in compensation.get("compensationTiers", []) if isinstance(tier, dict)
                      for component in tier.get("components", []) if isinstance(component, dict)
                      and isinstance(component.get("currencyCode"), str) and re.fullmatch(r"[A-Z]{3}", component["currencyCode"])}
        if len(currencies) == 1:
            currency = currencies.pop()
    if not all((external, title, original)):
        raise ValueError("Job record lacks its required source fields.")
    location = clipped("; ".join(dict.fromkeys(item for item in locations if isinstance(item, str) and item)), 230)
    employment = employment_label(employment) if isinstance(employment, str) else None
    employment = job_type(employment, title)
    workplace = workplace_label(job.get("workplaceType"))
    if not workplace and job.get("isRemote") is True:
        workplace = "Remote"
    return dict(external_id=str(external)[:100], title=title, url=original, apply_url=apply, url_key=url_key(original),
                location=location, country=country, employment=employment, workplace=workplace or workplace_label(location),
                category=clipped(category, 100), description=text[:60000], requirements=requirements_from_sections(text),
                salary=salary, currency=currency, published=published, deadline=None)


def collect_board(target, fetch):
    provider, slug, _ = target
    endpoint = f"{ENDPOINTS[provider]}/{quote(slug)}" + ("/jobs" if provider == "greenhouse" else "")
    try:
        raw = fetch(endpoint)
        if not isinstance(raw, list):
            raise ValueError("Board response is missing a job list.")
        mapped = [map_posting(job) if provider == "greenhouse" else map_extra(provider, job)
                  for job in raw if not (provider == "ashby" and isinstance(job, dict) and job.get("isListed") is False)]
        return endpoint, mapped, None
    except (ValueError, TypeError, AttributeError) as exc:
        return endpoint, [], str(exc)


def refresh(db, boards, fetch=fetch_board):
    targets = [("greenhouse", slug, label) for slug, label in configured_boards(boards)] if isinstance(boards, str) else list(boards)
    if not targets:
        return []
    with ThreadPoolExecutor(max_workers=min(5, len(targets))) as workers:
        fetched = list(workers.map(lambda target: collect_board(target, fetch), targets))
    results = []
    for (provider, slug, company), (endpoint, mapped, error) in zip(targets, fetched):
        source_id = f"{provider}:{slug}"
        source = db.get(Source, source_id)
        if source is None:
            source = Source(id=source_id, label=f"{company} · {LABELS[provider]}", url=endpoint)
            db.add(source)
        source.last_attempt = now()
        if error:
            source.error = error
            results.append(dict(source=source.label, error=source.error, count=0))
            continue
        existing = list(db.scalars(select(Opportunity).where(Opportunity.source_id == source_id)))
        by_external = {row.external_id: row for row in existing}
        by_url = {row.url_key: row for row in existing}
        seen, unique_urls = set(), set()
        for data in mapped:
            key = data["url_key"]
            if key in unique_urls or data["external_id"] in seen:
                continue
            unique_urls.add(key)
            row = by_external.get(data["external_id"])
            same_url = by_url.get(key)
            if same_url is not None and same_url is not row:
                if row is None:
                    seen.add(same_url.external_id)
                continue
            if row is None:
                row = Opportunity(source_id=source_id, company=company, first_seen=source.last_attempt)
                db.add(row)
            if (row.apply_url or row.url) != (data.get("apply_url") or data["url"]):
                row.link_checked_at = row.link_status = None
            for name, value in data.items():
                setattr(row, name, value)
            row.verified_at = source.last_attempt
            row.status = "active"
            by_external[row.external_id] = row
            by_url[row.url_key] = row
            seen.add(data["external_id"])
        for row in existing:
            if row.external_id not in seen:
                row.status = "removed"
        source.last_success, source.error = source.last_attempt, None
        results.append(dict(source=source.label, count=len(seen), error=None))
    db.commit()
    return results


def status_of(job):
    return "expired" if job.status == "active" and job.deadline and job.deadline < ist_today().isoformat() else job.status
