"""Azure Neural TTS integration — synthesizes a single speaker turn to an MP3 file."""

import os
import tempfile
import uuid

import azure.cognitiveservices.speech as speechsdk

from app.config import settings


async def synthesize_turn(text: str, voice: str) -> str:
    """
    Synthesize text to speech using Azure Neural TTS.
    Returns the path to the generated MP3 file.
    """
    speech_config = speechsdk.SpeechConfig(
        subscription=settings.azure_tts_key,
        region=settings.azure_tts_region,
    )
    speech_config.speech_synthesis_voice_name = voice
    speech_config.set_speech_synthesis_output_format(
        speechsdk.SpeechSynthesisOutputFormat.Audio16Khz32KBitRateMonoMp3
    )

    output_path = os.path.join(tempfile.gettempdir(), f"turn_{uuid.uuid4().hex}.mp3")
    audio_config = speechsdk.audio.AudioOutputConfig(filename=output_path)

    synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=speech_config, audio_config=audio_config
    )
    result = synthesizer.speak_text_async(text).get()

    if result.reason != speechsdk.ResultReason.SynthesizingAudioCompleted:
        raise RuntimeError(f"TTS failed for voice {voice}: {result.reason}")

    return output_path
