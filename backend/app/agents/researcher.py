"""
Node 1: Researcher
Calls external integrations to gather raw data for the week.
"""

from __future__ import annotations

import asyncio
import logging

from app.agents.state import GraphState
from app.integrations.arxiv_client import fetch_arxiv_papers
from app.integrations.github_client import fetch_github_trending
from app.integrations.producthunt_client import fetch_producthunt
from app.integrations.twitter_client import fetch_twitter_ai
from app.integrations.web_search_client import fetch_web_stories
from app.runtime.runs import run_tracker
from app.utils.markdown import compute_signal_score

logger = logging.getLogger(__name__)

SOURCE_TIMEOUT = 45


async def _fetch_source(name: str, coro) -> tuple[str, list]:
    try:
        result = await asyncio.wait_for(coro, timeout=SOURCE_TIMEOUT)
        logger.info("Researcher: fetched %s items from %s", len(result), name)
        return name, result
    except TimeoutError:
        logger.warning("Researcher: %s timed out after %ss — skipping", name, SOURCE_TIMEOUT)
        return name, []
    except Exception as exc:
        logger.warning("Researcher: %s failed (%s) — skipping", name, exc)
        return name, []


async def researcher_node(state: GraphState) -> GraphState:
    week_focus = state["week_focus"]
    run_id = state.get("run_id")
    logger.info("Researcher starting. Week focus: %s", week_focus)
    if run_id:
        run_tracker.append_event(run_id, "researcher", f"Gathering sources for “{week_focus}”")

    tasks = [
        _fetch_source("arxiv", fetch_arxiv_papers(week_focus)),
        _fetch_source("github", fetch_github_trending()),
        _fetch_source("twitter", fetch_twitter_ai(week_focus)),
        _fetch_source("web", fetch_web_stories(week_focus)),
        _fetch_source("producthunt", fetch_producthunt()),
    ]
    results = await asyncio.gather(*tasks)
    raw_research = {name: data for name, data in results}
    for key in ("web", "arxiv", "github", "twitter", "producthunt"):
        raw_research.setdefault(key, [])

    signal_score = compute_signal_score(raw_research)
    if run_id:
        counts = ", ".join(f"{key}:{len(raw_research[key])}" for key in raw_research)
        run_tracker.append_event(run_id, "researcher", f"Signal {signal_score} · {counts}")

    return {**state, "raw_research": raw_research, "signal_score": signal_score}
