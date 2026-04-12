"""
Node 5: Distributor
Fetches active subscribers and dispatches HTML email via Resend.
"""

import logging

from app.agents.state import GraphState
from app.integrations.resend_client import send_batch
from app.integrations.supabase_client import get_supabase

logger = logging.getLogger(__name__)

BATCH_SIZE = 50


async def distributor_node(state: GraphState) -> GraphState:
    logger.info("Distributor: fetching subscribers")

    supabase = get_supabase()
    result = supabase.table("subscribers").select("email").eq("status", "active").execute()
    subscribers = [row["email"] for row in result.data]
    logger.info(f"Distributor: {len(subscribers)} active subscribers")

    subject = f"The Context Window #{state['edition_number']}: Week in AI"
    sent_count = 0
    failed_emails: list[str] = []

    for i in range(0, len(subscribers), BATCH_SIZE):
        batch = subscribers[i : i + BATCH_SIZE]
        try:
            await send_batch(
                to=batch,
                subject=subject,
                html=state["html_email_content"],
                pdf_url=state.get("pdf_file_url"),
            )
            sent_count += len(batch)
        except Exception as e:
            logger.error(f"Distributor: batch {i // BATCH_SIZE} failed: {e}")
            failed_emails.extend(batch)

    # Record metrics
    supabase.table("campaign_metrics").insert(
        {
            "edition_id": None,  # populate after linking to media_archives id
            "emails_sent": sent_count,
            "open_rate": 0.0,
            "click_rate": 0.0,
        }
    ).execute()

    status = f"sent:{sent_count}" if not failed_emails else f"partial:{sent_count}:failed:{len(failed_emails)}"
    logger.info(f"Distributor: {status}")

    return {**state, "distribution_status": status}
