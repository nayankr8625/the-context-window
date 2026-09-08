"""Tests for the Researcher node."""

import pytest
from unittest.mock import patch

from app.agents.researcher import researcher_node
from app.agents.state import GraphState


@pytest.fixture
def base_state() -> GraphState:
    return GraphState(
        week_focus="LLM reasoning",
        raw_research={},
        master_markdown="",
        podcast_script="",
        audio_file_url="",
        pdf_file_url="",
        html_email_content="",
        edition_number=0,
        distribution_status="",
    )


@pytest.mark.asyncio
async def test_researcher_node_populates_all_keys(base_state):
    mock_papers = [{"title": "Test Paper", "authors": ["Author"], "abstract": "...", "url": "http://x"}]
    mock_repos = [{"repo": "owner/repo", "stars": 100, "description": "Test", "url": "http://g"}]
    mock_web = [{"title": "A shift", "url": "http://w", "summary": "Something moved"}]

    with (
        patch("app.agents.researcher.fetch_arxiv_papers", return_value=mock_papers),
        patch("app.agents.researcher.fetch_github_trending", return_value=mock_repos),
        patch("app.agents.researcher.fetch_twitter_ai", return_value=[]),
        patch("app.agents.researcher.fetch_web_stories", return_value=mock_web),
        patch("app.agents.researcher.fetch_producthunt", return_value=[]),
    ):
        result = await researcher_node(base_state)

    for key in ("web", "arxiv", "github", "twitter", "producthunt"):
        assert key in result["raw_research"]

    assert result["raw_research"]["arxiv"] == mock_papers
    assert result["raw_research"]["github"] == mock_repos
    assert result["raw_research"]["web"] == mock_web
    assert result["signal_score"] > 0


@pytest.mark.asyncio
async def test_researcher_handles_source_failure(base_state):
    with (
        patch("app.agents.researcher.fetch_arxiv_papers", side_effect=Exception("network error")),
        patch("app.agents.researcher.fetch_github_trending", return_value=[]),
        patch("app.agents.researcher.fetch_twitter_ai", return_value=[]),
        patch("app.agents.researcher.fetch_web_stories", return_value=[]),
        patch("app.agents.researcher.fetch_producthunt", return_value=[]),
    ):
        result = await researcher_node(base_state)

    assert result["raw_research"]["arxiv"] == []
    assert result["distribution_status"] == ""
