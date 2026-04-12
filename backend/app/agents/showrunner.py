"""
Node 3A: Showrunner
Converts master_markdown into a two-speaker podcast script, generates audio via Azure TTS.
"""

import logging

import anthropic

from app.agents.state import GraphState
from app.config import settings
from app.integrations.azure_tts import synthesize_turn
from app.media.audio_stitcher import stitch_audio_segments
from app.utils.prompts import SHOWRUNNER_SYSTEM_PROMPT, build_showrunner_user_prompt
from app.utils.storage import upload_audio

logger = logging.getLogger(__name__)

SPEAKER_VOICES = {
    "JENNY": "en-US-JennyNeural",
    "GUY": "en-US-GuyNeural",
}


def _parse_script_turns(script: str) -> list[dict]:
    """Parse [JENNY]: ... / [GUY]: ... lines into speaker turns."""
    turns = []
    for line in script.splitlines():
        line = line.strip()
        for speaker in SPEAKER_VOICES:
            prefix = f"[{speaker}]:"
            if line.startswith(prefix):
                turns.append({"speaker": speaker, "text": line[len(prefix):].strip()})
                break
    return turns


async def showrunner_node(state: GraphState) -> GraphState:
    logger.info("Showrunner starting podcast production")

    # Step 1: Generate podcast script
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
    podcast_script = message.content[0].text
    logger.info(f"Showrunner: script generated ({len(podcast_script)} chars)")

    # Step 2: TTS each turn
    turns = _parse_script_turns(podcast_script)
    audio_segments = []
    for turn in turns:
        voice = SPEAKER_VOICES[turn["speaker"]]
        segment_path = await synthesize_turn(text=turn["text"], voice=voice)
        audio_segments.append(segment_path)

    # Step 3: Stitch and upload
    stitched_path = stitch_audio_segments(audio_segments)
    audio_file_url = await upload_audio(stitched_path, folder="podcasts")

    logger.info(f"Showrunner: audio uploaded → {audio_file_url}")
    return {**state, "podcast_script": podcast_script, "audio_file_url": audio_file_url}
