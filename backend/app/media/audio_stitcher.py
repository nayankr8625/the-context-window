"""Stitches multiple MP3 segments into a single podcast file using pydub."""

import os
import tempfile
import uuid

from pydub import AudioSegment

SILENCE_BETWEEN_TURNS_MS = 400  # 0.4s pause between speaker turns


def stitch_audio_segments(segment_paths: list[str]) -> str:
    """
    Concatenates MP3 segments with brief silence between each turn.
    Returns path to the stitched MP3 file.
    """
    combined = AudioSegment.empty()
    silence = AudioSegment.silent(duration=SILENCE_BETWEEN_TURNS_MS)

    for i, path in enumerate(segment_paths):
        segment = AudioSegment.from_mp3(path)
        combined += segment
        if i < len(segment_paths) - 1:
            combined += silence

    output_path = os.path.join(tempfile.gettempdir(), f"podcast_{uuid.uuid4().hex}.mp3")
    combined.export(output_path, format="mp3", bitrate="128k")

    # Clean up temp segment files
    for path in segment_paths:
        try:
            os.remove(path)
        except OSError:
            pass

    return output_path
