from __future__ import annotations

import re
from pathlib import Path


def slugify(value: str) -> str:
    """Convert a topic string into a filesystem-friendly slug."""
    normalized = value.strip().lower()
    normalized = re.sub(r"[^a-z0-9]+", "_", normalized)
    normalized = re.sub(r"_+", "_", normalized).strip("_")
    return normalized or "untitled"


def ensure_dir(path: Path) -> Path:
    """Create a directory if it does not exist and return it."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def read_topics(topics_file: Path) -> list[str]:
    """Read non-empty topics from a plain text file."""
    if not topics_file.exists():
        raise FileNotFoundError(f"Topics file not found: {topics_file}")

    try:
        raw_content = topics_file.read_text(encoding="utf-8")
    except OSError:
        with open(topics_file, "r", encoding="utf-8") as handle:
            raw_content = handle.read()

    topics = [line.strip() for line in raw_content.splitlines()]
    return [topic for topic in topics if topic]
