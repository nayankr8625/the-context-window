from __future__ import annotations

import re
from typing import Any

from app.utils.markdown import (
    SECTION_ORDER,
    parse_sections,
    reading_minutes,
    section_to_html,
    word_count,
)


def _excerpt(markdown: str) -> str:
    sections = parse_sections(markdown)
    big = sections.get("Big Story") or markdown
    text = re.sub(r"[#*_`\[\]]+", "", big)
    text = " ".join(text.split())
    return text[:220] + ("…" if len(text) > 220 else "")


def present_archive(row: dict[str, Any]) -> dict[str, Any]:
    markdown = row.get("content_markdown") or ""
    return {
        "id": row.get("id"),
        "edition_number": row.get("edition_number"),
        "publish_date": row.get("publish_date"),
        "title": row.get("title"),
        "week_focus": row.get("week_focus") or "",
        "signal_score": row.get("signal_score") or 0,
        "pdf_url": row.get("pdf_url") or "",
        "podcast_url": row.get("podcast_url") or "",
        "excerpt": _excerpt(markdown),
        "reading_minutes": reading_minutes(markdown),
        "word_count": word_count(markdown),
    }


def present_archive_detail(row: dict[str, Any]) -> dict[str, Any]:
    markdown = row.get("content_markdown") or ""
    sections_raw = parse_sections(markdown)
    sections = []
    for name in SECTION_ORDER:
        content = sections_raw.get(name, "")
        if not content:
            continue
        sections.append(
            {
                "name": name,
                "slug": name.lower().replace(" ", "-"),
                "html": section_to_html(content),
                "markdown": content,
                "word_count": word_count(content),
            }
        )
    return {
        **present_archive(row),
        "content_markdown": markdown,
        "html_email_content": row.get("html_email_content") or "",
        "podcast_script": row.get("podcast_script") or "",
        "sections": sections,
    }
