"""
Node 4: Publisher
Writes edition to Supabase, assembles final HTML email.
"""

import logging
from datetime import datetime, timezone

from app.agents.state import GraphState
from app.integrations.supabase_client import get_supabase
from app.utils.email_renderer import render_email_html

logger = logging.getLogger(__name__)


async def publisher_node(state: GraphState) -> GraphState:
    logger.info("Publisher: writing to DB and assembling email")

    supabase = get_supabase()

    # Determine edition number
    result = supabase.table("media_archives").select("edition_number").order(
        "edition_number", desc=True
    ).limit(1).execute()
    last_edition = result.data[0]["edition_number"] if result.data else 0
    edition_number = last_edition + 1

    # Upsert archive record
    supabase.table("media_archives").upsert(
        {
            "edition_number": edition_number,
            "publish_date": datetime.now(timezone.utc).isoformat(),
            "title": f"Week in AI — Edition #{edition_number}",
            "content_markdown": state["master_markdown"],
            "pdf_url": state["pdf_file_url"],
            "podcast_url": state["audio_file_url"],
        }
    ).execute()
    logger.info(f"Publisher: edition #{edition_number} saved to Supabase")

    # Render email HTML
    html_email_content = render_email_html(
        master_markdown=state["master_markdown"],
        audio_url=state["audio_file_url"],
        pdf_url=state["pdf_file_url"],
        edition_number=edition_number,
    )

    return {**state, "edition_number": edition_number, "html_email_content": html_email_content}
