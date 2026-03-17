from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from metadata_generator import MetadataGenerator
from script_generator import ScriptGenerationError, ScriptGenerator
from subtitle_generator import SubtitleGenerationError, SubtitleGenerator
from tts_generator import TTSGenerationError, TTSGenerator
from utils import ensure_dir, read_topics, slugify
from video_renderer import VideoRenderError, VideoRenderer


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
TEMPLATE_PATH = BASE_DIR / "template" / "template.mp4"
TOPICS_FILE = DATA_DIR / "topics.txt"


def main() -> int:
    """Run the full content pipeline for every topic in the topics file."""
    load_dotenv(BASE_DIR / ".env")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("ERROR: OPENAI_API_KEY is not set.", file=sys.stderr)
        return 1

    if not TEMPLATE_PATH.exists() or TEMPLATE_PATH.stat().st_size == 0:
        print(
            f"ERROR: Template video is missing or empty at {TEMPLATE_PATH}. Add a real vertical MP4 before running.",
            file=sys.stderr,
        )
        return 1

    try:
        topics = read_topics(TOPICS_FILE)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if not topics:
        print("ERROR: No topics found in data/topics.txt", file=sys.stderr)
        return 1

    client = OpenAI(api_key=api_key)
    script_generator = ScriptGenerator(
        client,
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        language=os.getenv("SCRIPT_LANGUAGE", "en"),
    )
    tts_generator = TTSGenerator(
        client,
        model=os.getenv("OPENAI_TTS_MODEL", "gpt-4o-mini-tts"),
        voice=os.getenv("OPENAI_TTS_VOICE", "alloy"),
    )
    subtitle_font_size = int(os.getenv("SUBTITLE_FONT_SIZE", "56"))
    subtitle_generator = SubtitleGenerator(
        model_name=os.getenv("WHISPER_MODEL", "base"),
        font_size=subtitle_font_size,
    )
    video_renderer = VideoRenderer()
    metadata_generator = MetadataGenerator(language=os.getenv("SCRIPT_LANGUAGE", "en"))

    ensure_dir(OUTPUT_DIR)

    failures = 0
    for index, topic in enumerate(topics, start=1):
        folder_name = f"{index:02d}_{slugify(topic)}"
        topic_dir = ensure_dir(OUTPUT_DIR / folder_name)

        script_path = topic_dir / "script.txt"
        audio_path = topic_dir / "speech.mp3"
        subtitles_path = topic_dir / "subtitles.srt"
        animated_subtitles_path = topic_dir / "subtitles.ass"
        video_path = topic_dir / "final_video.mp4"
        metadata_path = topic_dir / "metadata.txt"

        print(f"\n--- Processing topic {index}/{len(topics)}: {topic} ---")
        try:
            script = script_generator.generate_script(topic)
            script_generator.save_script(script, script_path)
            print(f"Generated script: {script_path}")

            tts_generator.generate_speech(script, audio_path)
            print(f"Generated speech: {audio_path}")

            subtitle_generator.generate_subtitles(audio_path, subtitles_path, animated_subtitles_path)
            print(f"Generated subtitles: {subtitles_path}")
            print(f"Generated animated subtitles: {animated_subtitles_path}")

            video_renderer.render_video(TEMPLATE_PATH, audio_path, animated_subtitles_path, video_path)
            print(f"Rendered video: {video_path}")

            metadata = metadata_generator.build_metadata(topic, script)
            metadata_generator.save_metadata(metadata, metadata_path)
            print(f"Generated metadata: {metadata_path}")
        except (ScriptGenerationError, TTSGenerationError, SubtitleGenerationError, VideoRenderError) as exc:
            failures += 1
            print(f"FAILED for topic '{topic}': {exc}", file=sys.stderr)
        except Exception as exc:  # pragma: no cover - safety net for orchestration
            failures += 1
            print(f"UNEXPECTED ERROR for topic '{topic}': {exc}", file=sys.stderr)

    if failures:
        print(f"\nPipeline completed with {failures} failure(s).", file=sys.stderr)
        return 1

    print("\nPipeline completed successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
