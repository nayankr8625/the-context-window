"""First-run seed so the archive is alive before the first live pipeline."""

from __future__ import annotations

import logging

from app.config import settings
from app.media.audio_stitcher import write_demo_podcast
from app.media.pdf_generator import render_pdf
from app.store.repository import get_store
from app.utils.demo_content import seed_edition_markdown
from app.utils.email_renderer import render_email_html
from app.utils.markdown import extract_title
from app.utils.storage import upload_audio_sync, upload_pdf_sync

logger = logging.getLogger(__name__)


def seed_if_empty() -> None:
    if not settings.seed_on_empty:
        return
    store = get_store()
    if store.latest_archive():
        return

    markdown = seed_edition_markdown()
    title = extract_title(markdown, 0)
    try:
        audio_url = upload_audio_sync(write_demo_podcast(markdown), folder="podcasts")
        pdf_url = upload_pdf_sync(
            render_pdf(markdown, {}, 0, title=title, week_focus="Pilot issue", signal_score=74),
            folder="editions",
        )
    except Exception as exc:
        logger.warning("Seed media generation failed: %s", exc)
        audio_url = ""
        pdf_url = ""

    html = render_email_html(markdown, audio_url, pdf_url, 0, title=title)
    store.create_archive(
        {
            "edition_number": 0,
            "title": title,
            "content_markdown": markdown,
            "pdf_url": pdf_url,
            "podcast_url": audio_url,
            "html_email_content": html,
            "week_focus": "Pilot issue — the publication as a product",
            "signal_score": 74,
            "podcast_script": "",
        }
    )
    logger.info("Seeded pilot edition #0")
