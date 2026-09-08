"""Render the HTML email from master_markdown and media URLs."""

from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from app.config import settings
from app.utils.markdown import SECTION_ORDER, parse_sections, section_to_html

TEMPLATES_DIR = Path(__file__).parent.parent / "templates" / "email"
_env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=True)


def render_email_html(
    master_markdown: str,
    audio_url: str,
    pdf_url: str,
    edition_number: int,
    title: str | None = None,
    unsubscribe_url: str | None = None,
    archive_url: str | None = None,
) -> str:
    sections = {
        name: section_to_html(content) for name, content in parse_sections(master_markdown).items()
    }
    template = _env.get_template("newsletter.html")
    return template.render(
        edition_number=edition_number,
        title=title or f"Week in AI — Edition #{edition_number}",
        sections=sections,
        section_order=SECTION_ORDER,
        audio_url=audio_url,
        pdf_url=pdf_url,
        unsubscribe_url=unsubscribe_url or f"{settings.public_base_url}/unsubscribe",
        archive_url=archive_url
        or f"{settings.public_base_url}/archive/{edition_number}",
    )
