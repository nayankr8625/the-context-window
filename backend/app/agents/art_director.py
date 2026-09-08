"""
Node 3B: Art Director
Generates comic-style images via DALL-E 3 when available, compiles PDF via WeasyPrint.
"""

from __future__ import annotations

import logging

from app.agents.state import GraphState
from app.config import settings
from app.media.image_generator import generate_panel_image
from app.media.pdf_generator import render_pdf
from app.runtime.runs import run_tracker
from app.utils.storage import upload_pdf

logger = logging.getLogger(__name__)

IMAGE_STYLE_PREFIX = (
    "Editorial tech-magazine illustration, grain, phosphor violet light, "
    "bold ink, no text, no letters, no watermark. Subject: "
)

IMAGE_SECTIONS = ["Big Story", "Top Papers", "GitHub Repos", "Top Products"]


def _extract_section_concepts(master_markdown: str) -> dict[str, str]:
    concepts: dict[str, str] = {}
    current_section = None
    for line in master_markdown.splitlines():
        if line.startswith("## "):
            current_section = line[3:].strip()
        elif current_section in IMAGE_SECTIONS and line.strip() and current_section not in concepts:
            concepts[current_section] = line.strip()[:120]
    return concepts


async def art_director_node(state: GraphState) -> GraphState:
    logger.info("Art Director starting PDF production")
    run_id = state.get("run_id")
    dry_run = bool(state.get("dry_run"))
    if run_id:
        run_tracker.append_event(run_id, "art_director", "Composing the magazine PDF")

    images: dict[str, str] = {}
    if not dry_run and settings.has_openai:
        concepts = _extract_section_concepts(state["master_markdown"])
        for section, concept in concepts.items():
            prompt = IMAGE_STYLE_PREFIX + concept
            size = "1792x1024" if section == "Big Story" else "1024x1024"
            try:
                images[section] = await generate_panel_image(prompt=prompt, size=size)
                logger.info("Art Director: image generated for '%s'", section)
            except Exception as exc:
                logger.warning("Art Director: image generation failed for '%s': %s", section, exc)
    elif run_id:
        run_tracker.append_event(run_id, "art_director", "Skipping DALL-E panels — typographic edition")

    pdf_path = render_pdf(
        master_markdown=state["master_markdown"],
        images=images,
        edition_number=state.get("edition_number", 0),
        title=state.get("title") or "",
        week_focus=state.get("week_focus") or "",
        signal_score=state.get("signal_score") or 0,
    )
    pdf_file_url = await upload_pdf(pdf_path, folder="editions")
    logger.info("Art Director: PDF uploaded → %s", pdf_file_url)
    if run_id:
        run_tracker.append_event(run_id, "art_director", "PDF edition filed")
    return {"pdf_file_url": pdf_file_url}
