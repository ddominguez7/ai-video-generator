from __future__ import annotations

import re
from pathlib import Path

import whisper


class SubtitleGenerationError(RuntimeError):
    """Raised when subtitle generation fails."""


class SubtitleGenerator:
    """Generate SRT and animated ASS subtitles from narration audio using Whisper."""

    def __init__(self, model_name: str = "base", font_size: int = 56) -> None:
        self.model_name = model_name
        self.font_size = font_size
        self._model = None

    @property
    def model(self):
        if self._model is None:
            self._model = whisper.load_model(self.model_name)
        return self._model

    def generate_subtitles(self, audio_path: Path, srt_output_path: Path, ass_output_path: Path) -> None:
        """Transcribe an MP3 file and save standard and animated subtitle files."""
        if not audio_path.exists():
            raise SubtitleGenerationError(f"Audio file not found: {audio_path}")

        try:
            result = self.model.transcribe(str(audio_path), verbose=False, word_timestamps=True)
        except Exception as exc:  # pragma: no cover - model/runtime path
            raise SubtitleGenerationError(f"Whisper transcription failed: {exc}") from exc

        segments = result.get("segments", [])
        if not segments:
            raise SubtitleGenerationError("No subtitle segments were generated")

        srt_content = self._segments_to_srt(segments)
        ass_content = self._segments_to_ass(segments)
        srt_output_path.write_text(srt_content, encoding="utf-8")
        ass_output_path.write_text(ass_content, encoding="utf-8")

    def _segments_to_srt(self, segments: list[dict]) -> str:
        lines: list[str] = []
        for index, segment in enumerate(segments, start=1):
            start = self._format_timestamp(float(segment["start"]))
            end = self._format_timestamp(float(segment["end"]))
            text = segment.get("text", "").strip()
            lines.extend([str(index), f"{start} --> {end}", text, ""])
        return "\n".join(lines).strip() + "\n"

    def _segments_to_ass(self, segments: list[dict]) -> str:
        header = self._ass_header(self.font_size)
        events: list[str] = []

        for segment in segments:
            words = self._extract_words(segment)
            if not words:
                continue

            chunk_size = 3
            for index in range(0, len(words), chunk_size):
                chunk = words[index : index + chunk_size]
                start = self._format_ass_timestamp(float(chunk[0]["start"]))
                end = self._format_ass_timestamp(float(chunk[-1]["end"]))
                text = self._build_karaoke_line(chunk)
                events.append(f"Dialogue: 0,{start},{end},Caption,,0,0,0,,{text}")

        if not events:
            raise SubtitleGenerationError("Could not build animated subtitle events from Whisper output")

        return header + "\n".join(events) + "\n"

    def _extract_words(self, segment: dict) -> list[dict]:
        extracted: list[dict] = []
        raw_words = segment.get("words") or []

        for raw_word in raw_words:
            word_text = (raw_word.get("word") or "").strip()
            start = raw_word.get("start")
            end = raw_word.get("end")
            if not word_text or start is None or end is None:
                continue
            cleaned = re.sub(r"\s+", " ", word_text)
            extracted.append({"word": cleaned, "start": float(start), "end": float(end)})

        return extracted

    def _build_karaoke_line(self, words: list[dict]) -> str:
        line_effect = r"{\an5\fad(100,140)\blur0.4\bord6\shad0\fscx100\fscy100}"
        parts: list[str] = [line_effect]
        for word in words:
            duration_cs = max(1, int(round((float(word["end"]) - float(word["start"])) * 100)))
            safe_word = self._escape_ass_text(str(word["word"]))
            word_effect = r"{\rCaption\t(0,70,\fscx142\fscy142)\t(70,180,\fscx100\fscy100)\1c&H00F5FF&\bord7}"
            parts.append(f"{{\\kf{duration_cs}}}{word_effect}{safe_word}")
        return " ".join(parts)

    @staticmethod
    def _ass_header(font_size: int) -> str:
        return f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Arial,{font_size},&H00FFFFFF,&H0000F5FF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,5,0,5,120,120,920,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    @staticmethod
    def _escape_ass_text(text: str) -> str:
        return text.replace("\\", r"\\").replace("{", r"\{").replace("}", r"\}")

    @staticmethod
    def _format_timestamp(seconds: float) -> str:
        milliseconds = int(round(seconds * 1000))
        hours, milliseconds = divmod(milliseconds, 3_600_000)
        minutes, milliseconds = divmod(milliseconds, 60_000)
        secs, milliseconds = divmod(milliseconds, 1_000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"

    @staticmethod
    def _format_ass_timestamp(seconds: float) -> str:
        centiseconds = int(round(seconds * 100))
        hours, centiseconds = divmod(centiseconds, 360000)
        minutes, centiseconds = divmod(centiseconds, 6000)
        secs, centiseconds = divmod(centiseconds, 100)
        return f"{hours}:{minutes:02d}:{secs:02d}.{centiseconds:02d}"
