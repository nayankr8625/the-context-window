"""Stitches multiple MP3 segments into a single podcast file using pydub."""

from __future__ import annotations

import os
import tempfile
import uuid
from pathlib import Path

SILENCE_BETWEEN_TURNS_MS = 400

# Small valid MP3 frame so demo mode works without ffmpeg.
_MINIMAL_MP3 = bytes.fromhex(
    "fff340c0000000000000000000000000000000000000000000000000000000"
    "00000000000000000000000000000000000000000000000000000000000000"
)


def stitch_audio_segments(segment_paths: list[str]) -> str:
    from pydub import AudioSegment

    combined = AudioSegment.empty()
    silence = AudioSegment.silent(duration=SILENCE_BETWEEN_TURNS_MS)

    for index, path in enumerate(segment_paths):
        segment = AudioSegment.from_mp3(path)
        combined += segment
        if index < len(segment_paths) - 1:
            combined += silence

    output_path = os.path.join(tempfile.gettempdir(), f"podcast_{uuid.uuid4().hex}.mp3")
    combined.export(output_path, format="mp3", bitrate="128k")

    for path in segment_paths:
        try:
            os.remove(path)
        except OSError:
            pass

    return output_path


def write_demo_podcast(script: str) -> str:
    """Write a short placeholder MP3 so the archive player still has a file."""
    output_path = os.path.join(tempfile.gettempdir(), f"podcast_{uuid.uuid4().hex}.mp3")
    try:
        from pydub import AudioSegment
        from pydub.generators import Sine

        tone = Sine(220).to_audio_segment(duration=420).apply_gain(-18)
        pause = AudioSegment.silent(duration=280)
        bed = (tone + pause) * 6
        note = AudioSegment.silent(duration=min(4000, 800 + len(script) // 8))
        (bed + note).export(output_path, format="mp3", bitrate="96k")
        return output_path
    except Exception:
        Path(output_path).write_bytes(_MINIMAL_MP3 * 32)
        return output_path
