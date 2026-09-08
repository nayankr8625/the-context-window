"""
Community pulse client.

Twitter/X is paywalled. We treat Hacker News comments-as-stories plus any
future MCP Twitter tool as the community source, and keep this module as the
stable interface the Researcher calls.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

import httpx

logger = logging.getLogger(__name__)

HN_URL = "https://hn.algolia.com/api/v1/search"


async def fetch_twitter_ai(topic: str, max_results: int = 20) -> list[dict]:
    since = int((datetime.now(timezone.utc) - timedelta(days=7)).timestamp())
    params = {
        "query": topic,
        "tags": "comment",
        "hitsPerPage": max_results,
        "numericFilters": f"created_at_i>{since}",
    }
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(HN_URL, params=params)
            response.raise_for_status()
            data = response.json()
    except Exception as exc:
        logger.warning("Community pulse source failed: %s", exc)
        return []

    posts = []
    for hit in data.get("hits", []):
        text = (hit.get("comment_text") or "").strip()
        if len(text) < 40:
            continue
        posts.append(
            {
                "text": text[:280],
                "url": f"https://news.ycombinator.com/item?id={hit.get('objectID')}",
                "author": hit.get("author") or "anon",
                "source": "hackernews",
            }
        )
    return posts[:max_results]
