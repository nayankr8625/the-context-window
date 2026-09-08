"""
Node 5: Distributor
Fetches active subscribers and dispatches HTML email via Resend or the local outbox.
"""

from __future__ import annotations

import logging

from app.agents.state import GraphState
from app.integrations.resend_client import send_batch
from app.runtime.runs import run_tracker
from app.store.repository import get_store

logger = logging.getLogger(__name__)

BATCH_SIZE = 50


async def distributor_node(state: GraphState) -> GraphState:
    logger.info("Distributor: fetching subscribers")
    run_id = state.get("run_id")
    store = get_store()

    if state.get("skip_distribution") or state.get("dry_run"):
        status = "skipped:dry_run" if state.get("dry_run") else "skipped"
        if run_id:
            run_tracker.append_event(run_id, "distributor", "Distribution skipped")
        store.record_metrics(
            {
                "edition_id": state.get("edition_id"),
                "emails_sent": 0,
            }
        )
        return {**state, "distribution_status": status}

    subscribers = [row["email"] for row in store.list_subscribers(status="active")]
    logger.info("Distributor: %s active subscribers", len(subscribers))
    if run_id:
        run_tracker.append_event(run_id, "distributor", f"{len(subscribers)} active subscribers")

    subject = f"The Context Window #{state['edition_number']}: {state.get('title') or 'Week in AI'}"
    sent_count = 0
    failed_emails: list[str] = []
    provider = "none"

    for index in range(0, len(subscribers), BATCH_SIZE):
        batch = subscribers[index : index + BATCH_SIZE]
        try:
            result = await send_batch(
                to=batch,
                subject=subject,
                html=state["html_email_content"],
                pdf_url=state.get("pdf_file_url"),
            )
            sent_count += int(result.get("sent") or 0)
            provider = result.get("provider") or provider
        except Exception as exc:
            logger.error("Distributor: batch %s failed: %s", index // BATCH_SIZE, exc)
            failed_emails.extend(batch)

    store.record_metrics(
        {
            "edition_id": state.get("edition_id"),
            "emails_sent": sent_count,
            "open_rate": 0.0,
            "click_rate": 0.0,
        }
    )

    if not subscribers:
        status = "sent:0"
    elif failed_emails:
        status = f"partial:{sent_count}:failed:{len(failed_emails)}:{provider}"
    else:
        status = f"sent:{sent_count}:{provider}"

    logger.info("Distributor: %s", status)
    if run_id:
        run_tracker.append_event(run_id, "distributor", status)
    return {**state, "distribution_status": status}
