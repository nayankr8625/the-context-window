"""
Node 1: Researcher
Calls external integrations to gather raw data for the week.
"""

import asyncio
import logging

from app.agents.state import GraphState
from app.integrations.arxiv_client import fetch_arxiv_papers
from app.integrations.github_client import fetch_github_trending
from app.integrations.twitter_client import fetch_twitter_ai

logger = logging.getLogger(__name__)

SOURCE_TIMEOUT = 45  # seconds per source


async def _fetch_source(name: str, coro) -> tuple[str, list]:
    try:
        result = await asyncio.wait_for(coro, timeout=SOURCE_TIMEOUT)
        logger.info(f"Researcher: fetched {len(result)} items from {name}")
        return name, result
    except asyncio.TimeoutError:
        logger.warning(f"Researcher: {name} timed out after {SOURCE_TIMEOUT}s — skipping")
        return name, []
    except Exception as e:
        logger.warning(f"Researcher: {name} failed ({e}) — skipping")
        return name, []


async def researcher_node(state: GraphState) -> GraphState:
    week_focus = state["week_focus"]
    logger.info(f"Researcher starting. Week focus: {week_focus}")

    tasks = [
        _fetch_source("arxiv", fetch_arxiv_papers(week_focus)),
        _fetch_source("github", fetch_github_trending()),
        _fetch_source("twitter", fetch_twitter_ai(week_focus)),
        # web and producthunt: add clients when MCP tools are wired up
    ]

    results = await asyncio.gather(*tasks)
    raw_research = {name: data for name, data in results}

    # Ensure all expected keys exist
    for key in ("web", "arxiv", "github", "twitter", "producthunt"):
        raw_research.setdefault(key, [])

    return {**state, "raw_research": raw_research}
