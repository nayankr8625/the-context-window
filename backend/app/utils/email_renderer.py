"""Render the HTML email from master_markdown and media URLs."""

import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

TEMPLATES_DIR = Path(__file__).parent.parent / "templates" / "email"
_env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=True)

SECTION_ORDER = [
    "Big Story",
    "Quick Updates",
    "Top Papers",
    "GitHub Repos",
    "Learning Corner",
    "Top Products",
    "Community Pulse",
    "Closing Notes",
]


def _parse_sections(master_markdown: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current: str | None = None
    lines: list[str] = []

    for line in master_markdown.splitlines():
        if line.startswith("## "):
            if current:
                sections[current] = "\n".join(lines).strip()
            current = line[3:].strip()
            lines = []
        else:
            lines.append(line)

    if current:
        sections[current] = "\n".join(lines).strip()

    return sections


def render_email_html(
    master_markdown: str,
    audio_url: str,
    pdf_url: str,
    edition_number: int,
) -> str:
    sections = _parse_sections(master_markdown)
    template = _env.get_template("newsletter.html")
    return template.render(
        edition_number=edition_number,
        sections=sections,
        section_order=SECTION_ORDER,
        audio_url=audio_url,
        pdf_url=pdf_url,
    )
