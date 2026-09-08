"""Resend email dispatch client with a local outbox fallback."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)


async def send_batch(to: list[str], subject: str, html: str, pdf_url: str | None = None) -> dict:
    if not to:
        return {"provider": "none", "sent": 0}

    if settings.has_resend:
        import resend

        resend.api_key = settings.resend_api_key
        params: dict = {
            "from": settings.resend_from,
            "reply_to": settings.resend_reply_to,
            "to": to,
            "subject": subject,
            "html": html,
        }
        resend.Emails.send(params)
        return {"provider": "resend", "sent": len(to)}

    outbox = Path(settings.data_dir) / "outbox"
    outbox.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    payload = {
        "to": to,
        "subject": subject,
        "pdf_url": pdf_url,
        "html": html,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    (outbox / f"{stamp}-{len(to)}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    logger.info("Resend not configured — wrote %s recipients to local outbox", len(to))
    return {"provider": "outbox", "sent": len(to)}
