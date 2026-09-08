"""
Node 3A: Showrunner
Converts master_markdown into a two-speaker podcast script and generates audio.
"""

from __future__ import annotations

import logging

from app.agents.state import GraphState
from app.config import settings
from app.integrations.azure_tts import synthesize_turn
from app.media.audio_stitcher import stitch_audio_segments, write_demo_podcast
from app.runtime.runs import run_tracker
from app.utils.demo_content import synthesize_podcast_script
from app.utils.prompts import SHOWRUNNER_SYSTEM_PROMPT, build_showrunner_user_prompt
from app.utils.storage import upload_audio

logger = logging.getLogger(__name__)

SPEAKER_VOICES = {
    "JENNY": "en-US-JennyNeural",
    "GUY": "en-US-GuyNeural",
}


def _parse_script_turns(script: str) -> list[dict]:
    turns = []
    for line in script.splitlines():
        line = line.strip()
        for speaker in SPEAKER_VOICES:
            prefix = f"[{speaker}]:"
            if line.startswith(prefix):
                turns.append({"speaker": speaker, "text": line[len(prefix) :].strip()})
                break
    return turns


async def _write_script(state: GraphState) -> str:
    if settings.has_anthropic:
        try:
            import anthropic

            client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
            message = await client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=4096,
                system=SHOWRUNNER_SYSTEM_PROMPT,
                messages=[
                    {
                        "role": "user",
                        "content": build_showrunner_user_prompt(state["master_markdown"]),
                    }
                ],
            )
            return message.content[0].text
        except Exception as exc:
            logger.warning("Showrunner Claude call failed (%s) — using desk script", exc)
    return synthesize_podcast_script(state["master_markdown"])


async def showrunner_node(state: GraphState) -> GraphState:
    logger.info("Showrunner starting podcast production")
    run_id = state.get("run_id")
    dry_run = bool(state.get("dry_run"))
    if run_id:
        run_tracker.append_event(run_id, "showrunner", "Writing the two-host script")

    podcast_script = await _write_script(state)
    logger.info("Showrunner: script generated (%s chars)", len(podcast_script))

    if dry_run or not settings.has_azure_tts:
        stitched_path = write_demo_podcast(podcast_script)
        if run_id:
            reason = "dry run" if dry_run else "Azure TTS not configured"
            run_tracker.append_event(run_id, "showrunner", f"Packed a studio placeholder ({reason})")
    else:
        turns = _parse_script_turns(podcast_script)
        audio_segments = []
        for turn in turns:
            voice = SPEAKER_VOICES[turn["speaker"]]
            segment_path = await synthesize_turn(text=turn["text"], voice=voice)
            audio_segments.append(segment_path)
        stitched_path = stitch_audio_segments(audio_segments)

    audio_file_url = await upload_audio(stitched_path, folder="podcasts")
    logger.info("Showrunner: audio uploaded → %s", audio_file_url)
    if run_id:
        run_tracker.append_event(run_id, "showrunner", "Podcast file ready")
    return {"podcast_script": podcast_script, "audio_file_url": audio_file_url}
