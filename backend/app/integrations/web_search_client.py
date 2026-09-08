"""Open-web research via Hacker News (Algolia) plus DuckDuckGo HTML fallback."""

from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta, timezone
from html import unescape

import httpx

logger = logging.getLogger(__name__)

HN_URL = "https://hn.algolia.com/api/v1/search"
DDG_URL = "https://html.duckduckgo.com/html/"


def _strip_tags(value: str) -> str:
    return re.sub(r"<[^>]+>", "", unescape(value or "")).strip()


async def fetch_web_stories(topic: str, max_results: int = 8) -> list[dict]:
    stories = await _fetch_hn(topic, max_results)
    if len(stories) >= 3:
        return stories
    ddg = await _fetch_duckduckgo(topic, max_results)
    seen = {item["url"] for item in stories}
    for item in ddg:
        if item["url"] not in seen:
            stories.append(item)
    return stories[:max_results]


async def _fetch_hn(topic: str, max_results: int) -> list[dict]:
    since = int((datetime.now(timezone.utc) - timedelta(days=14)).timestamp())
    params = {
        "query": topic,
        "tags": "story",
        "hitsPerPage": max_results,
        "numericFilters": f"created_at_i>{since}",
    }
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(HN_URL, params=params)
            response.raise_for_status()
            data = response.json()
    except Exception as exc:
        logger.warning("Hacker News search failed: %s", exc)
        return []

    stories = []
    for hit in data.get("hits", []):
        url = hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
        stories.append(
            {
                "title": hit.get("title") or "Untitled",
                "url": url,
                "summary": (hit.get("story_text") or "")[:280],
                "source": "hackernews",
                "points": hit.get("points") or 0,
            }
        )
    return stories


async def _fetch_duckduckgo(topic: str, max_results: int) -> list[dict]:
    try:
        async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
            response = await client.post(
                DDG_URL,
                data={"q": f"{topic} AI", "b": ""},
                headers={"User-Agent": "TheContextWindow/1.0"},
            )
            response.raise_for_status()
            html = response.text
    except Exception as exc:
        logger.warning("DuckDuckGo search failed: %s", exc)
        return []

    titles = re.findall(r'class="result__a"[^>]*>(.*?)</a>', html, flags=re.I | re.S)
    urls = re.findall(r'class="result__a"[^>]*href="([^"]+)"', html, flags=re.I)
    snippets = re.findall(r'class="result__snippet"[^>]*>(.*?)</(?:a|td|div)>', html, flags=re.I | re.S)

    stories = []
    for title, url, snippet in zip(titles, urls, snippets or [""] * len(titles)):
        stories.append(
            {
                "title": _strip_tags(title),
                "url": unescape(url),
                "summary": _strip_tags(snippet)[:280],
                "source": "web",
            }
        )
        if len(stories) >= max_results:
            break
    return stories
