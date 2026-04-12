"""Supabase Storage helpers for uploading audio and PDF files."""

import mimetypes
import os

from app.integrations.supabase_client import get_supabase

BUCKET = "media-assets"


async def upload_audio(local_path: str, folder: str = "podcasts") -> str:
    return _upload_file(local_path, folder, content_type="audio/mpeg")


async def upload_pdf(local_path: str, folder: str = "editions") -> str:
    return _upload_file(local_path, folder, content_type="application/pdf")


def _upload_file(local_path: str, folder: str, content_type: str) -> str:
    supabase = get_supabase()
    filename = os.path.basename(local_path)
    storage_path = f"{folder}/{filename}"

    with open(local_path, "rb") as f:
        supabase.storage.from_(BUCKET).upload(
            path=storage_path,
            file=f,
            file_options={"content-type": content_type},
        )

    public_url = supabase.storage.from_(BUCKET).get_public_url(storage_path)
    return public_url
