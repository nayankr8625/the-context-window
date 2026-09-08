"""Upload helpers: Supabase Storage when configured, local media directory otherwise."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from app.config import settings

BUCKET = "media-assets"


def _media_root() -> Path:
    root = Path(settings.data_dir) / "media"
    root.mkdir(parents=True, exist_ok=True)
    return root


def _public_url(folder: str, filename: str) -> str:
    return f"{settings.api_base_url.rstrip('/')}/api/v1/media/{folder}/{filename}"


def _upload_local(local_path: str, folder: str) -> str:
    dest_dir = _media_root() / folder
    dest_dir.mkdir(parents=True, exist_ok=True)
    filename = os.path.basename(local_path)
    dest = dest_dir / filename
    shutil.copy2(local_path, dest)
    return _public_url(folder, filename)


def _upload_file(local_path: str, folder: str, content_type: str) -> str:
    if not settings.has_supabase:
        return _upload_local(local_path, folder)

    from app.integrations.supabase_client import get_supabase

    supabase = get_supabase()
    filename = os.path.basename(local_path)
    storage_path = f"{folder}/{filename}"
    with open(local_path, "rb") as handle:
        supabase.storage.from_(BUCKET).upload(
            path=storage_path,
            file=handle,
            file_options={"content-type": content_type},
        )
    return supabase.storage.from_(BUCKET).get_public_url(storage_path)


def upload_audio_sync(local_path: str, folder: str = "podcasts") -> str:
    return _upload_file(local_path, folder, content_type="audio/mpeg")


def upload_pdf_sync(local_path: str, folder: str = "editions") -> str:
    return _upload_file(local_path, folder, content_type="application/pdf")


async def upload_audio(local_path: str, folder: str = "podcasts") -> str:
    return upload_audio_sync(local_path, folder)


async def upload_pdf(local_path: str, folder: str = "editions") -> str:
    return upload_pdf_sync(local_path, folder)


def resolve_media_file(folder: str, filename: str) -> Path | None:
    path = _media_root() / folder / filename
    if path.exists() and path.is_file():
        return path
    return None
