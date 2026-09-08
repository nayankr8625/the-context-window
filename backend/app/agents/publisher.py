"""
Node 4: Publisher
Writes edition to the store and assembles the final HTML email.
"""

from __future__ import annotations

import logging

from app.agents.state import GraphState
from app.runtime.runs import run_tracker
from app.store.repository import get_store
from app.utils.email_renderer import render_email_html
from app.utils.markdown import extract_title

logger = logging.getLogger(__name__)


async def publisher_node(state: GraphState) -> GraphState:
    logger.info("Publisher: writing to store and assembling email")
    run_id = state.get("run_id")
    store = get_store()

    edition_number = store.next_edition_number()
    title = extract_title(state["master_markdown"], edition_number)
    html_email_content = render_email_html(
        master_markdown=state["master_markdown"],
        audio_url=state.get("audio_file_url") or "",
        pdf_url=state.get("pdf_file_url") or "",
        edition_number=edition_number,
        title=title,
    )

    record = store.create_archive(
        {
            "edition_number": edition_number,
            "title": title,
            "content_markdown": state["master_markdown"],
            "pdf_url": state.get("pdf_file_url") or "",
            "podcast_url": state.get("audio_file_url") or "",
            "html_email_content": html_email_content,
            "week_focus": state.get("week_focus") or "",
            "signal_score": state.get("signal_score") or 0,
            "podcast_script": state.get("podcast_script") or "",
        }
    )
    logger.info("Publisher: edition #%s saved (%s)", edition_number, record.get("id"))
    if run_id:
        run_tracker.append_event(run_id, "publisher", f"Filed edition #{edition_number}: {title}")

    return {
        **state,
        "edition_number": edition_number,
        "edition_id": record.get("id", ""),
        "title": title,
        "html_email_content": html_email_content,
    }
