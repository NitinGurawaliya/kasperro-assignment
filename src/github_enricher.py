"""Enriches candidate data with public GitHub activity and repository signals."""

import re
from datetime import datetime, timedelta, timezone
from typing import Optional
from urllib.parse import urlparse
import httpx
from src.config import GITHUB_API_BASE, GITHUB_TIMEOUT_SECONDS, GITHUB_TOKEN
from src.models import GithubEnrichment

# Cache per-username within a single run — do not re-fetch the same profile twice.
_github_cache: dict[str, GithubEnrichment] = {}
_USERNAME_PATTERN = re.compile(r"^(?!-)[A-Za-z0-9-]{1,39}(?<!-)$")
_RELEVANT_REPO_TERMS = ("python", "ai", "llm", "rag", "agent", "machine learning", "ml")


def _extract_username(github_url: str) -> Optional[str]:
    """Return a valid GitHub username from a profile URL or bare username."""
    value = github_url.strip()
    if not value or value.casefold() in {"github", "github.com", "www.github.com"}:
        return None
    candidate: Optional[str] = None
    if "github.com" in value.casefold():
        parsed = urlparse(value if "://" in value else f"https://{value}")
        if parsed.hostname and parsed.hostname.casefold() in {"github.com", "www.github.com"}:
            candidate = parsed.path.strip("/").split("/", 1)[0]
    elif "/" not in value and ":" not in value and "?" not in value:
        candidate = value
    if not candidate or candidate.casefold() == "github" or not _USERNAME_PATTERN.fullmatch(candidate):
        return None
    return candidate


async def enrich_github(github_url: Optional[str]) -> GithubEnrichment:
    """Look up recent GitHub activity and maintained relevant repositories."""
    username = _extract_username(github_url) if github_url else None
    if username is None:
        return GithubEnrichment(status="missing", score=0, summary="No GitHub profile listed.")
    cache_key = username.casefold()
    if cache_key in _github_cache:
        return _github_cache[cache_key]
    headers = {"Accept": "application/vnd.github+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    try:
        async with httpx.AsyncClient(timeout=GITHUB_TIMEOUT_SECONDS, headers=headers) as client:
            profile_response = await client.get(f"{GITHUB_API_BASE}/users/{username}")
            if profile_response.status_code == 404:
                return GithubEnrichment(status="private_or_not_found", score=0, summary="GitHub profile is private or not found.")
            if profile_response.status_code in {403, 429}:
                return GithubEnrichment(status="rate_limited", score=0, summary="GitHub API rate limit reached.")
            profile_response.raise_for_status()
            events_response = await client.get(f"{GITHUB_API_BASE}/users/{username}/events/public")
            repos_response = await client.get(f"{GITHUB_API_BASE}/users/{username}/repos", params={"per_page": 100, "sort": "updated"})
            for response in (events_response, repos_response):
                if response.status_code == 404:
                    return GithubEnrichment(status="private_or_not_found", score=0, summary="GitHub profile data is private or not found.")
                if response.status_code in {403, 429}:
                    return GithubEnrichment(status="rate_limited", score=0, summary="GitHub API rate limit reached.")
                response.raise_for_status()
        recent_cutoff = datetime.now(timezone.utc) - timedelta(days=180)
        recent_events = sum(datetime.fromisoformat(event["created_at"].replace("Z", "+00:00")) >= recent_cutoff for event in events_response.json() if event.get("created_at"))
        recent_score = 5 if recent_events >= 10 else 4 if recent_events >= 5 else 3 if recent_events >= 2 else 2 if recent_events else 0
        maintained_cutoff = datetime.now(timezone.utc) - timedelta(days=365)
        relevant_repos = 0
        for repo in repos_response.json():
            searchable = " ".join(filter(None, [repo.get("language"), repo.get("name"), repo.get("description"), *repo.get("topics", [])])).casefold()
            pushed_at = repo.get("pushed_at")
            is_recent = pushed_at and datetime.fromisoformat(pushed_at.replace("Z", "+00:00")) >= maintained_cutoff
            if not repo.get("archived") and is_recent and any(term in searchable for term in _RELEVANT_REPO_TERMS):
                relevant_repos += 1
        repo_score = 5 if relevant_repos >= 4 else relevant_repos + 1 if relevant_repos else 0
        enrichment = GithubEnrichment(status="ok", score=min(10, recent_score + repo_score), summary=f"{recent_events} public events in the last 180 days; {relevant_repos} maintained Python/AI-relevant public repositories.")
        _github_cache[cache_key] = enrichment
        return enrichment
    except httpx.TimeoutException:
        return GithubEnrichment(status="error", score=0, summary="GitHub lookup timed out.")
    except httpx.HTTPStatusError as error:
        if error.response.status_code in {403, 429}:
            return GithubEnrichment(status="rate_limited", score=0, summary="GitHub API rate limit reached.")
        if error.response.status_code == 404:
            return GithubEnrichment(status="private_or_not_found", score=0, summary="GitHub profile is private or not found.")
        return GithubEnrichment(status="error", score=0, summary="GitHub lookup failed.")
    except Exception:
        return GithubEnrichment(status="error", score=0, summary="GitHub lookup failed.")
