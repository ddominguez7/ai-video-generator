from __future__ import annotations

import shlex
import subprocess
from pathlib import Path


class VideoRenderError(RuntimeError):
    """Raised when final video rendering fails."""


class VideoRenderer:
    """Render a TikTok-optimized video with narration and animated subtitles using FFmpeg."""

    def __init__(self, ffmpeg_binary: str = "ffmpeg") -> None:
        self.ffmpeg_binary = ffmpeg_binary

    def render_video(
        self,
        template_path: Path,
        audio_path: Path,
        subtitles_path: Path,
        output_path: Path,
    ) -> None:
        """Combine template video, audio, and subtitles into a final MP4 file."""
        for required in (template_path, audio_path, subtitles_path):
            if not required.exists():
                raise VideoRenderError(f"Required file not found: {required}")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        subtitle_filter = self._build_subtitle_filter(subtitles_path)
        command = [
            self.ffmpeg_binary,
            "-y",
            "-stream_loop",
            "-1",
            "-i",
            str(template_path),
            "-i",
            str(audio_path),
            "-vf",
            subtitle_filter,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "23",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-pix_fmt",
            "yuv420p",
            "-shortest",
            "-r",
            "30",
            "-s",
            "1080x1920",
            str(output_path),
        ]

        completed = subprocess.run(command, capture_output=True, text=True)
        if completed.returncode != 0:
            raise VideoRenderError(
                "FFmpeg render failed:\n"
                f"Command: {' '.join(shlex.quote(part) for part in command)}\n"
                f"STDERR:\n{completed.stderr}"
            )

        if not output_path.exists() or output_path.stat().st_size == 0:
            raise VideoRenderError(f"Rendered video file was not created: {output_path}")

    @staticmethod
    def _build_subtitle_filter(subtitles_path: Path) -> str:
        escaped = str(subtitles_path).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
        return f"ass='{escaped}'"
