"""Renders the comic-style PDF using WeasyPrint, with a tiny PDF fallback."""

from __future__ import annotations

import logging
import os
import tempfile
import uuid
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from app.utils.markdown import SECTION_ORDER, parse_sections, section_to_html

logger = logging.getLogger(__name__)

TEMPLATES_DIR = Path(__file__).parent.parent / "templates" / "pdf"
_env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=False)


def _minimal_pdf(title: str, edition_number: int) -> bytes:
    safe_title = (title or f"The Context Window #{edition_number}").replace("\\", " ")[:80]
    stream = f"BT /F1 18 Tf 72 720 Td ({safe_title}) Tj ET"
    return f"""%PDF-1.1
1 0 obj<< /Type /Catalog /Pages 2 0 R >>endobj
2 0 obj<< /Type /Pages /Kids [3 0 R] /Count 1 >>endobj
3 0 obj<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>endobj
4 0 obj<< /Length {len(stream)} >>stream
{stream}
endstream
endobj
5 0 obj<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000274 00000 n 
0000000364 00000 n 
trailer<< /Size 6 /Root 1 0 R >>
startxref
444
%%EOF
""".encode("latin-1", errors="replace")


def render_pdf(
    master_markdown: str,
    images: dict[str, str],
    edition_number: int,
    title: str = "",
    week_focus: str = "",
    signal_score: int = 0,
) -> str:
    sections_html = {
        name: section_to_html(content) for name, content in parse_sections(master_markdown).items()
    }
    template = _env.get_template("layout.html")
    rendered_html = template.render(
        edition_number=edition_number,
        title=title or f"The Context Window #{edition_number}",
        week_focus=week_focus,
        signal_score=signal_score,
        sections=sections_html,
        section_order=SECTION_ORDER,
        images=images,
    )

    output_path = os.path.join(tempfile.gettempdir(), f"edition_{uuid.uuid4().hex}.pdf")
    try:
        from weasyprint import HTML

        HTML(string=rendered_html, base_url=str(TEMPLATES_DIR)).write_pdf(output_path)
    except Exception as exc:
        logger.warning("WeasyPrint unavailable (%s) — writing fallback PDF", exc)
        Path(output_path).write_bytes(_minimal_pdf(title, edition_number))
    return output_path
