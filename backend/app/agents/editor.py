"""
Node 2: Editor
Synthesizes raw_research into master_markdown using Claude 4.6.
"""

import logging

import anthropic

from app.agents.state import GraphState
from app.config import settings
from app.utils.prompts import EDITOR_SYSTEM_PROMPT, build_editor_user_prompt

logger = logging.getLogger(__name__)


async def editor_node(state: GraphState) -> GraphState:
    logger.info("Editor starting synthesis")

    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    message = await client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=8192,
        system=EDITOR_SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": build_editor_user_prompt(
                    week_focus=state["week_focus"],
                    raw_research=state["raw_research"],
                ),
            }
        ],
    )

    master_markdown = message.content[0].text
    logger.info(f"Editor produced {len(master_markdown)} chars of master_markdown")

    return {**state, "master_markdown": master_markdown}
