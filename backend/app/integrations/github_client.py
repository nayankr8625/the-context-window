"""Fetches trending AI/ML GitHub repositories."""

import httpx

from app.config import settings

TRENDING_URL = "https://api.github.com/search/repositories"


async def fetch_github_trending(max_results: int = 10) -> list[dict]:
    headers = {"Accept": "application/vnd.github+json"}
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"

    params = {
        "q": "topic:machine-learning topic:artificial-intelligence created:>2026-03-01",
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
                "description": item.get("description", ""),
                "url": item["html_url"],
                "language": item.get("language", ""),
            }
        )

    return repos
