"""Fetches trending AI/ML GitHub repositories from the last two weeks."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import httpx

from app.config import settings

TRENDING_URL = "https://api.github.com/search/repositories"


async def fetch_github_trending(max_results: int = 10) -> list[dict]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "TheContextWindow/1.0"}
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"

    since = (datetime.now(timezone.utc) - timedelta(days=14)).date().isoformat()
    params = {
        "q": (
            "topic:machine-learning OR topic:artificial-intelligence OR topic:llm "
            f"created:>{since}"
        ),
        "sort": "stars",
        "order": "desc",
        "per_page": max_results,
    }

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(TRENDING_URL, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()

    repos = []
    for item in data.get("items", []):
        repos.append(
            {
                "repo": item["full_name"],
                "stars": item["stargazers_count"],
                "description": item.get("description") or "",
                "url": item["html_url"],
                "language": item.get("language") or "",
            }
        )
    return repos
