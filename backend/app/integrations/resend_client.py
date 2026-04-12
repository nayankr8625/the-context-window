"""Resend email dispatch client."""

import resend

from app.config import settings


async def send_batch(to: list[str], subject: str, html: str, pdf_url: str | None = None) -> None:
    resend.api_key = settings.resend_api_key

    params: resend.Emails.SendParams = {
        "from": "The Context Window <newsletter@thecontextwindow.ai>",
        "reply_to": "hello@thecontextwindow.ai",
        "to": to,
        "subject": subject,
        "html": html,
    }

    resend.Emails.send(params)
