from __future__ import annotations

from pathlib import Path

from openai import OpenAI


class TTSGenerationError(RuntimeError):
    """Raised when speech generation fails."""


class TTSGenerator:
    """Generate narration audio from a script using OpenAI TTS."""

    def __init__(
        self,
        client: OpenAI,
        model: str = "gpt-4o-mini-tts",
        voice: str = "alloy",
    ) -> None:
        self.client = client
        self.model = model
        self.voice = voice

    def generate_speech(self, script: str, output_path: Path) -> None:
        """Convert a text script into an MP3 narration file."""
        try:
            with self.client.audio.speech.with_streaming_response.create(
                model=self.model,
                voice=self.voice,
                input=script,
            ) as response:
                response.stream_to_file(str(output_path))
        except Exception as exc:  # pragma: no cover - network/API path
            raise TTSGenerationError(f"Failed to generate speech audio: {exc}") from exc

        if not output_path.exists() or output_path.stat().st_size == 0:
            raise TTSGenerationError(f"Speech output was not created: {output_path}")
