from __future__ import annotations

from pathlib import Path

from openai import OpenAI


class ScriptGenerationError(RuntimeError):
    """Raised when script generation fails."""


class ScriptGenerator:
    """Generate short, engaging tech scripts for social video."""

    def __init__(self, client: OpenAI, model: str = "gpt-4o-mini", language: str = "en") -> None:
        self.client = client
        self.model = model
        self.language = language

    def generate_script(self, topic: str) -> str:
        """Generate a ~20 second script for a given topic."""
        prompt = self._build_prompt(topic, self.language)

        try:
            response = self.client.responses.create(
                model=self.model,
                input=prompt,
                temperature=0.9,
            )
            script = (response.output_text or "").strip()
        except Exception as exc:  # pragma: no cover - network/API path
            raise ScriptGenerationError(f"Failed to generate script for '{topic}': {exc}") from exc

        if not script:
            raise ScriptGenerationError(f"Received empty script for topic '{topic}'")

        return script

    def save_script(self, script: str, output_path: Path) -> None:
        """Persist the generated script to disk."""
        output_path.write_text(script, encoding="utf-8")

    @staticmethod
    def _build_prompt(topic: str, language: str) -> str:
        language_name = "English" if language.lower().startswith("en") else "Spanish"
        return f"""
You are writing a short-form vertical video script for TikTok, Reels, and YouTube Shorts.

Topic: {topic}
Output language: {language_name}

Requirements:
- The script must fit roughly 18 to 20 seconds of spoken narration.
- Target about 40 to 55 spoken words total.
- The first 2 seconds must be a hard hook that creates curiosity immediately.
- The topic must be deeply summarized: only the most useful, high-signal information.
- The structure must follow this timing:
    0–2s: Hook
    3–10s: Main value
    11–16s: Strong insight or tip
    17–20s: Loop trigger that connects naturally back to the opening idea
- The ending must feel like a seamless loop if the video restarts.
- Use short, punchy sentences that are easy to narrate fast.
- Avoid fluff, filler, long intros, or generic definitions.
- Make it sound sharp, informative, and built for retention.
- Write the entire narration in {language_name}.
- Return plain narration text only.
- No bullet points, no stage directions, no emojis.
- Do not label sections.
- Do not mention timestamps.
""".strip()
