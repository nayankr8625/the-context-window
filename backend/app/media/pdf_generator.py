"""Renders the comic-style PDF using WeasyPrint."""

import os
import tempfile
import uuid
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML

TEMPLATES_DIR = Path(__file__).parent.parent / "templates" / "pdf"
_env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=False)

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


def render_pdf(master_markdown: str, images: dict[str, str], edition_number: int) -> str:
    sections_raw = _parse_sections(master_markdown)

    # Convert each section markdown → HTML
    sections_html = {
        name: markdown.markdown(content, extensions=["extra"])
        for name, content in sections_raw.items()
    }

    template = _env.get_template("layout.html")
    rendered_html = template.render(
        edition_number=edition_number,
        sections=sections_html,
        section_order=SECTION_ORDER,
        images=images,
    )

    output_path = os.path.join(tempfile.gettempdir(), f"edition_{uuid.uuid4().hex}.pdf")
    HTML(string=rendered_html, base_url=str(TEMPLATES_DIR)).write_pdf(output_path)

    return output_path
