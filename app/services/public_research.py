"""Permitted public source lookups used as evidence, with no authenticated scraping."""
import re
from urllib.parse import urlsplit

import httpx


def reddit_reports(settings, company, role):
    if not all((settings.reddit_client_id, settings.reddit_client_secret, settings.reddit_user_agent)):
        return [], "Reddit API access is not configured."
    try:
        with httpx.Client(timeout=httpx.Timeout(6, connect=4), headers={"User-Agent": settings.reddit_user_agent}) as client:
            token = client.post("https://www.reddit.com/api/v1/access_token",
                auth=(settings.reddit_client_id, settings.reddit_client_secret), data={"grant_type": "client_credentials"})
            token.raise_for_status()
            response = client.get("https://oauth.reddit.com/search", headers={"Authorization": "Bearer " + token.json()["access_token"]},
                params={"q": f'"{company}" "{role}" interview', "limit": 15, "sort": "relevance", "type": "link"})
            response.raise_for_status()
            reports = []
            for item in response.json()["data"]["children"]:
                post = item["data"]
                title, summary = str(post.get("title", "")), str(post.get("selftext", ""))
                text = (title + " " + summary).casefold()
                path = post.get("permalink", "")
                if post.get("over_18") or not path.startswith("/r/") or company.casefold() not in text or role.casefold() not in text or not re.search(r"\b(?:my interview|i interviewed|interview experience|i was asked|they asked me)\b", text):
                    continue
                reports.append({"title": title[:180], "summary": summary[:1400], "role": role, "company": company,
                    "date": post.get("created_utc"), "url": "https://www.reddit.com" + path, "kind": "Candidate-reported discussion"})
            return reports[:5], None
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        return [], "Reddit could not be reached."


def github_repositories(links):
    evidence = []
    with httpx.Client(timeout=httpx.Timeout(4, connect=3), headers={"Accept": "application/vnd.github+json"}) as client:
        for link in links[:12]:
            try:
                url = urlsplit(link)
                if url.scheme != "https" or url.netloc.lower() != "github.com" or not re.fullmatch(r"/[\w.-]+/[\w.-]+/?", url.path):
                    continue
                response = client.get("https://api.github.com/repos" + url.path.rstrip("/"))
                response.raise_for_status()
                repo = response.json()
                if repo.get("private") or not repo.get("full_name"):
                    continue
                evidence.append({"title": repo["full_name"], "language": repo.get("language"), "description": (repo.get("description") or "")[:280],
                    "url": "https://github.com" + url.path.rstrip("/"), "kind": "Public project link"})
                if len(evidence) == 3:
                    break
            except (httpx.HTTPError, ValueError, AttributeError, TypeError):
                continue
    return evidence
