"""Bounded checks of known public application hosts."""
import re
from urllib.parse import urljoin, urlsplit

import httpx

HOSTS = {"boards.greenhouse.io", "job-boards.greenhouse.io", "boards.eu.greenhouse.io",
         "job-boards.eu.greenhouse.io", "jobs.lever.co", "jobs.eu.lever.co", "jobs.ashbyhq.com"}
APPLY = re.compile(rb'job-application|application_form|application-form|apply-button|apply for this job|apply now|id="application"', re.I)


def approved(url):
    try:
        parts = urlsplit(url)
    except (TypeError, ValueError):
        return None
    if parts.scheme == "https" and parts.hostname in HOSTS and parts.netloc == parts.hostname:
        return parts
    return None


def check(url, client):
    original = approved(url)
    if not original:
        return "unknown", None
    identity = original.path.rstrip("/").removesuffix("/apply")
    try:
        for _ in range(4):
            with client.stream("GET", url) as response:
                code = response.status_code
                if code in (301, 302, 303, 307, 308):
                    url = urljoin(url, response.headers.get("location", ""))
                    final = approved(url)
                    if not final or final.path.rstrip("/").removesuffix("/apply") != identity:
                        return "unknown", code
                    continue
                if code in (404, 410):
                    return "not_found", code
                if code != 200:
                    return "unknown", code
                page = bytearray()
                for chunk in response.iter_bytes():
                    page.extend(chunk)
                    if APPLY.search(page):
                        return "confirmed", code
                    if len(page) >= 750_000:
                        break
                return "unknown", code
    except httpx.HTTPError:
        pass
    return "unknown", None
