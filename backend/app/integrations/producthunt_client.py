"""Product Hunt AI launches via the public Atom/RSS feed."""

from __future__ import annotations

import logging
import re
from html import unescape

import httpx

logger = logging.getLogger(__name__)

FEED_URLS = [
    "https://www.producthunt.com/topics/artificial-intelligence.atom",
    "https://www.producthunt.com/topics/artificial-intelligence.rss",
]


def _strip(value: str) -> str:
    return re.sub(r"<[^>]+>", "", unescape(value or "")).strip()


async def fetch_producthunt(max_results: int = 8) -> list[dict]:
    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
        for url in FEED_URLS:
            try:
                response = await client.get(url, headers={"User-Agent": "TheContextWindow/1.0"})
                response.raise_for_status()
                return _parse_feed(response.text, max_results)
            except Exception as exc:
                logger.warning("Product Hunt feed %s failed: %s", url, exc)
    return []


def _parse_feed(xml: str, max_results: int) -> list[dict]:
    items = []
    entries = re.findall(r"<entry>(.*?)</entry>", xml, flags=re.S | re.I) or re.findall(
        r"<item>(.*?)</item>", xml, flags=re.S | re.I
    )
    for entry in entries[:max_results]:
        title = _first(entry, r"<title[^>]*>(.*?)</title>")
        link = _first(entry, r"<link[^>]*href=\"([^\"]+)\"") or _first(entry, r"<link>(.*?)</link>")
        summary = _first(entry, r"<summary[^>]*>(.*?)</summary>") or _first(
            entry, r"<description>(.*?)</description>"
        )
        items.append(
            {
                "name": _strip(title) or "Untitled product",
                "url": unescape(link or ""),
                "tagline": _strip(summary)[:220],
                "source": "producthunt",
            }
        )
    return items


def _first(blob: str, pattern: str) -> str:
    match = re.search(pattern, blob, flags=re.S | re.I)
    return match.group(1).strip() if match else ""
