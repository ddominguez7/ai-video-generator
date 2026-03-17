from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class MetadataPackage:
    """Structured publication metadata for a short-form video."""

    topic: str
    youtube_title: str
    youtube_title_alternatives: list[str]
    youtube_description: str
    youtube_tags: list[str]
    youtube_keywords: list[str]
    thumbnail_text_options: list[str]
    youtube_cta: str
    tiktok_caption: str
    tiktok_caption_alternatives: list[str]
    tiktok_description: str
    tiktok_hashtags: list[str]
    tiktok_hashtag_alternatives: list[str]
    pinned_comment: str
    hook_options: list[str]
    next_video_ideas: list[str]


class MetadataGenerator:
    """Create platform-ready metadata files for YouTube and TikTok."""

    def __init__(self, language: str = "en") -> None:
        self.language = language.lower()

    def build_metadata(self, topic: str, script: str) -> MetadataPackage:
        normalized_topic = topic.strip()
        simplified_topic = self._simplify_topic(normalized_topic)
        title_topic = simplified_topic or normalized_topic

        youtube_title = f"What Is {title_topic}? Explained in 20 Seconds"
        youtube_title_alternatives = [
            f"{title_topic} Explained in 20 Seconds",
            f"What Is {title_topic} and Why Does Everyone Use It?",
            f"{title_topic} for Beginners: Simple Explanation",
            f"What {title_topic} Actually Does",
            f"Why {title_topic} Runs Modern Apps",
        ]

        keywords = self._build_keywords(title_topic)
        youtube_description = self._build_youtube_description(title_topic, keywords)
        youtube_tags = self._build_youtube_tags(title_topic, keywords)

        tiktok_caption = f"What is {title_topic}? Explained in 20 seconds 👀"
        tiktok_caption_alternatives = [
            f"{title_topic} is easier to understand than you think",
            f"This is why {title_topic} powers modern apps",
            f"Trying to understand {title_topic}? Start here",
            f"{title_topic} explained without the boring jargon",
            f"If you learn DevOps, you need to know this",
        ]

        tiktok_description = (
            f"{title_topic} explained in simple words.\n"
            "If you're learning DevOps, cloud, Docker, or SRE, this is one concept you need to understand."
        )

        return MetadataPackage(
            topic=normalized_topic,
            youtube_title=youtube_title,
            youtube_title_alternatives=youtube_title_alternatives,
            youtube_description=youtube_description,
            youtube_tags=youtube_tags,
            youtube_keywords=keywords,
            thumbnail_text_options=[
                f"{title_topic} in 20s",
                f"What {title_topic} Does",
                f"Why {title_topic} Matters",
                "The Brain Behind Modern Apps",
            ],
            youtube_cta="Follow for more DevOps and cloud concepts explained simply.",
            tiktok_caption=tiktok_caption,
            tiktok_caption_alternatives=tiktok_caption_alternatives,
            tiktok_description=tiktok_description,
            tiktok_hashtags=[
                self._to_hashtag(title_topic),
                "#devops",
                "#cloudcomputing",
                "#docker",
                "#sre",
                "#platformengineering",
                "#techtok",
                "#softwareengineering",
                "#cloud",
                "#learntok",
            ],
            tiktok_hashtag_alternatives=[
                "#programming",
                "#tech",
                "#coding",
                "#infra",
                "#cloudengineer",
                "#devopslife",
                "#containers",
                "#careerintech",
                "#techcareer",
                "#engineering",
            ],
            pinned_comment="Which concept should I explain next: Docker, CI/CD, SRE, or Terraform?",
            hook_options=[
                "The biggest apps in the world rely on this",
                f"{title_topic} is the reason modern apps scale",
                "If you're learning DevOps, start with this",
            ],
            next_video_ideas=[
                "What is Docker?",
                "What is CI/CD?",
                "What is SRE?",
                "What is Platform Engineering?",
                "What is Infrastructure as Code?",
            ],
        )

    def save_metadata(self, metadata: MetadataPackage, output_path: Path) -> None:
        output_path.write_text(self._render_text(metadata), encoding="utf-8")

    def _render_text(self, metadata: MetadataPackage) -> str:
        return "\n".join(
            [
                f"VIDEO METADATA — {metadata.topic.upper()}",
                "",
                "Topic:",
                metadata.topic,
                "",
                "Objective:",
                "Create ready-to-publish titles, descriptions, tags, and hashtags for YouTube and TikTok with a focus on reach, clarity, retention, and short-form tech positioning.",
                "",
                "==================================================",
                "YOUTUBE",
                "==================================================",
                "",
                "Recommended primary title:",
                metadata.youtube_title,
                "",
                "Alternative title options:",
                *[f"{index}. {title}" for index, title in enumerate(metadata.youtube_title_alternatives, start=1)],
                "",
                "Recommended description:",
                metadata.youtube_description,
                "",
                "Recommended YouTube tags:",
                ", ".join(metadata.youtube_tags),
                "",
                "Secondary SEO keywords:",
                *[f"- {keyword}" for keyword in metadata.youtube_keywords],
                "",
                "Suggested thumbnail / visual hook:",
                "Short thumbnail text:",
                metadata.thumbnail_text_options[0],
                "",
                "Alternatives:",
                *[f"- {option}" for option in metadata.thumbnail_text_options[1:]],
                "",
                "Recommended CTA:",
                metadata.youtube_cta,
                "",
                "==================================================",
                "TIKTOK",
                "==================================================",
                "",
                "Recommended primary caption:",
                metadata.tiktok_caption,
                "",
                "Alternative caption options:",
                *[f"{index}. {caption}" for index, caption in enumerate(metadata.tiktok_caption_alternatives, start=1)],
                "",
                "Recommended short TikTok description:",
                metadata.tiktok_description,
                "",
                "Recommended TikTok hashtags:",
                " ".join(metadata.tiktok_hashtags),
                "",
                "Alternative hashtags to rotate:",
                " ".join(metadata.tiktok_hashtag_alternatives),
                "",
                "Suggested pinned comment:",
                metadata.pinned_comment,
                "",
                "Suggested spoken hook / opening line options:",
                *[f"- {hook}" for hook in metadata.hook_options],
                "",
                "==================================================",
                "PUBLISHING STRATEGY",
                "==================================================",
                "",
                "Recommended approach:",
                "- Keep titles simple and clear",
                "- Avoid too much technical jargon in the first line",
                f"- Prioritize curiosity + clarity + main keyword ({self._simplify_topic(metadata.topic)})",
                f"- Repeat the keyword \"{self._simplify_topic(metadata.topic)}\" across title, description, and tags",
                "",
                "Best practices to improve reach:",
                "- Publish one focused piece per topic",
                "- Use a strong hook in the first 2 seconds",
                "- Keep the message inside a real 20-second window",
                "- End with a line that naturally connects back to the opening to support the loop",
                "- Keep subtitles large and easy to read",
                "- End with a question to drive comments",
                "- Repurpose the same video across YouTube Shorts, TikTok, and Instagram Reels",
                "",
                "Next video ideas to keep your content consistent:",
                *[f"- {idea}" for idea in metadata.next_video_ideas],
                "",
                "Note:",
                "This file was generated automatically alongside the video to speed up publishing across social platforms.",
                "",
                "Author:",
                "Created by David Dominguez",
                "",
                "License:",
                "MIT (see LICENSE file)",
            ]
        )

    def _simplify_topic(self, topic: str) -> str:
        cleaned = topic.strip().rstrip("?!. ")
        lowered = cleaned.lower()
        prefixes = ["what is ", "what are ", "que es ", "qué es "]
        for prefix in prefixes:
            if lowered.startswith(prefix):
                return cleaned[len(prefix):].strip().title()
        return cleaned.title()

    def _build_keywords(self, topic_name: str) -> list[str]:
        lowered = topic_name.lower()
        return [
            f"{lowered} explained simply",
            f"what does {lowered} do",
            f"{lowered} in simple terms",
            f"why {lowered} matters",
            f"{lowered} for devops beginners",
        ]

    def _build_youtube_description(self, topic_name: str, keywords: list[str]) -> str:
        return "\n".join(
            [
                f"What is {topic_name}, and why is it everywhere in modern cloud infrastructure?",
                "",
                f"In this short video, I break down {topic_name} in a simple way: what it is, how it works, and why companies use it to run and scale containerized applications.",
                "",
                "If you're learning DevOps, cloud, Docker, platform engineering, or SRE, this is one of the core concepts you need to understand.",
                "",
                "Topics covered:",
                f"- What {topic_name} is",
                "- Why containers need orchestration",
                "- How it helps scale apps",
                "- Why it matters in cloud environments",
                "",
                "If you want more short videos about DevOps, Kubernetes, Docker, SRE, cloud, and platform engineering, follow for more.",
                "",
                f"#{topic_name.replace(' ', '')} #DevOps #CloudComputing #Docker #SRE #PlatformEngineering #TechExplained #Cloud #Infrastructure #SoftwareEngineering",
                "",
                f"SEO support: {', '.join(keywords)}",
            ]
        )

    def _build_youtube_tags(self, topic_name: str, keywords: list[str]) -> list[str]:
        lowered = topic_name.lower()
        return [
            lowered,
            f"what is {lowered}",
            f"{lowered} explained",
            f"{lowered} for beginners",
            "devops",
            "cloud computing",
            "docker",
            "sre",
            "site reliability engineering",
            "platform engineering",
            "containers",
            "container orchestration",
            f"{lowered} tutorial",
            "cloud infrastructure",
            "software engineering",
            "tech shorts",
            "tech explained",
            "infrastructure as code",
            "cloud engineering",
            "modern apps",
            *keywords,
        ]

    def _to_hashtag(self, value: str) -> str:
        compact = "".join(character for character in value.title() if character.isalnum())
        return f"#{compact}" if compact else "#Tech"