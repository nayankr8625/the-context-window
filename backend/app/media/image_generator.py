"""DALL-E 3 image generation for comic-style PDF panels."""

import os
import tempfile
import uuid

import httpx
from openai import AsyncOpenAI

from app.config import settings

_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=settings.openai_api_key)
    return _client


async def generate_panel_image(prompt: str, size: str = "1024x1024") -> str:
    """
    Generate a comic-style panel image via DALL-E 3.
    Returns local path to downloaded PNG.
    """
    client = _get_client()

    response = await client.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size=size,  # type: ignore[arg-type]
        quality="standard",
        n=1,
    )

    image_url = response.data[0].url

    # Download image to temp file
    output_path = os.path.join(tempfile.gettempdir(), f"panel_{uuid.uuid4().hex}.png")
    async with httpx.AsyncClient(timeout=60) as http:
        img_response = await http.get(image_url)
        img_response.raise_for_status()
        with open(output_path, "wb") as f:
            f.write(img_response.content)

    return output_path
