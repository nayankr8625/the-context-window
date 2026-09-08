"""Fetches recent AI papers from Arxiv using the arxiv Python client."""

from __future__ import annotations

import asyncio
import logging

import arxiv

logger = logging.getLogger(__name__)


def _search_sync(topic: str, max_results: int) -> list[dict]:
    client = arxiv.Client(page_size=min(max_results, 25), delay_seconds=1.0)
    query = f'ti:"{topic}" OR abs:"{topic}" OR all:"{topic}"'
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.SubmittedDate,
        sort_order=arxiv.SortOrder.Descending,
    )
    papers = []
    for result in client.results(search):
        papers.append(
            {
                "title": result.title,
                "authors": [author.name for author in result.authors[:4]],
                "abstract": (result.summary or "")[:500],
                "url": result.entry_id,
                "published": result.published.isoformat() if result.published else None,
            }
        )
    return papers


async def fetch_arxiv_papers(topic: str, max_results: int = 10) -> list[dict]:
    try:
        return await asyncio.to_thread(_search_sync, topic, max_results)
    except Exception as exc:
        logger.warning("Arxiv fallback query failed (%s); retrying broader search", exc)
        try:
            return await asyncio.to_thread(_search_sync, "artificial intelligence", max_results)
        except Exception as retry_exc:
            logger.warning("Arxiv search failed: %s", retry_exc)
            return []
