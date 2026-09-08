"""Tests for the Editor node."""

import pytest
from unittest.mock import AsyncMock, patch

from app.agents.editor import editor_node
from app.agents.state import GraphState


MOCK_MASTER_MARKDOWN = """## Big Story
Test big story content.

## Quick Updates
- Update 1
- Update 2

## Top Papers
Paper content here.

## GitHub Repos
Repo content here.

## Learning Corner
Learning content here.

## Top Products
Products content here.

## Community Pulse
Community content here.

## Closing Notes
Closing content here.
"""


@pytest.fixture
def base_state() -> GraphState:
    return GraphState(
        week_focus="AI agents",
        raw_research={"web": [], "arxiv": [], "github": [], "twitter": [], "producthunt": []},
        master_markdown="",
        podcast_script="",
        audio_file_url="",
        pdf_file_url="",
        html_email_content="",
        edition_number=0,
        distribution_status="",
    )


@pytest.mark.asyncio
async def test_editor_fallback_without_anthropic(base_state):
    result = await editor_node(base_state)
    assert "## Big Story" in result["master_markdown"]
    assert "## Closing Notes" in result["master_markdown"]
    assert result["week_focus"] == "AI agents"


@pytest.mark.asyncio
async def test_editor_node_produces_master_markdown(base_state):
    mock_message = AsyncMock()
    mock_message.content = [AsyncMock(text=MOCK_MASTER_MARKDOWN)]

    with (
        patch("app.agents.editor.settings") as mock_settings,
        patch("anthropic.AsyncAnthropic") as mock_client_cls,
    ):
        mock_settings.has_anthropic = True
        mock_settings.anthropic_api_key = "test-key"
        mock_client = AsyncMock()
        mock_client.messages.create = AsyncMock(return_value=mock_message)
        mock_client_cls.return_value = mock_client
        result = await editor_node(base_state)

    assert result["master_markdown"] == MOCK_MASTER_MARKDOWN
    assert "Big Story" in result["master_markdown"]


@pytest.mark.asyncio
async def test_editor_node_preserves_state_fields(base_state):
    result = await editor_node(base_state)
    assert result["week_focus"] == "AI agents"
    assert result["raw_research"] == base_state["raw_research"]
