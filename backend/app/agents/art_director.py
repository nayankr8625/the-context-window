"""
Node 3B: Art Director
Generates comic-style images via DALL-E 3, compiles PDF via WeasyPrint.
"""

import logging

from app.agents.state import GraphState
from app.media.image_generator import generate_panel_image
from app.media.pdf_generator import render_pdf
from app.utils.storage import upload_pdf

logger = logging.getLogger(__name__)

IMAGE_STYLE_PREFIX = (
    "Comic book panel, bold ink lines, vibrant colors, futuristic tech aesthetic. Subject: "
)

# Sections that get a generated image (others are text-only)
IMAGE_SECTIONS = ["Big Story", "Top Papers", "GitHub Repos", "Top Products"]


def _extract_section_concepts(master_markdown: str) -> dict[str, str]:
    """Return {section_name: one-line concept} for image generation."""
    concepts: dict[str, str] = {}
    current_section = None
    for line in master_markdown.splitlines():
        if line.startswith("## "):
            current_section = line[3:].strip()
        elif current_section in IMAGE_SECTIONS and line.strip() and current_section not in concepts:
            # First non-empty content line as the concept
            concepts[current_section] = line.strip()[:120]
    return concepts


async def art_director_node(state: GraphState) -> GraphState:
    logger.info("Art Director starting PDF production")

    concepts = _extract_section_concepts(state["master_markdown"])

    # Generate images (async, limited to IMAGE_SECTIONS)
    images: dict[str, str] = {}
    for section, concept in concepts.items():
        prompt = IMAGE_STYLE_PREFIX + concept
        size = "1792x1024" if section == "Big Story" else "1024x1024"
        try:
            image_path = await generate_panel_image(prompt=prompt, size=size)
            images[section] = image_path
            logger.info(f"Art Director: image generated for '{section}'")
        except Exception as e:
            logger.warning(f"Art Director: image generation failed for '{section}': {e}")

    # Render PDF
    pdf_path = render_pdf(
        master_markdown=state["master_markdown"],
        images=images,
        edition_number=state.get("edition_number", 0),
    )

    pdf_file_url = await upload_pdf(pdf_path, folder="editions")
    logger.info(f"Art Director: PDF uploaded → {pdf_file_url}")

    return {**state, "pdf_file_url": pdf_file_url}
