"""
Node 2: Editor
Synthesizes raw_research into master_markdown using Claude, or a local desk fallback.
"""

from __future__ import annotations

import logging

from app.agents.state import GraphState
from app.config import settings
from app.runtime.runs import run_tracker
from app.utils.demo_content import synthesize_master_markdown
from app.utils.prompts import EDITOR_SYSTEM_PROMPT, build_editor_user_prompt

logger = logging.getLogger(__name__)


async def editor_node(state: GraphState) -> GraphState:
    logger.info("Editor starting synthesis")
    run_id = state.get("run_id")
    if run_id:
        run_tracker.append_event(run_id, "editor", "Synthesizing the eight-section letter")

    if settings.has_anthropic:
        try:
            import anthropic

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
            logger.info("Editor produced %s chars via Claude", len(master_markdown))
        except Exception as exc:
            logger.warning("Editor Claude call failed (%s) — using desk fallback", exc)
            master_markdown = synthesize_master_markdown(state["week_focus"], state["raw_research"])
            if run_id:
                run_tracker.append_event(run_id, "editor", "Claude unavailable, wrote the desk draft", "warn")
    else:
        master_markdown = synthesize_master_markdown(state["week_focus"], state["raw_research"])
        logger.info("Editor produced %s chars via desk fallback", len(master_markdown))
        if run_id:
            run_tracker.append_event(run_id, "editor", "Wrote the desk draft (demo mode)")

    if run_id:
        run_tracker.append_event(run_id, "editor", f"Master markdown ready ({len(master_markdown)} chars)")
    return {**state, "master_markdown": master_markdown}
