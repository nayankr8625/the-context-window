"""Shared markdown section parsing used by email, PDF, API, and seed content."""

from __future__ import annotations

import re

import markdown as md

SECTION_ORDER = [
    "Big Story",
    "Quick Updates",
    "Top Papers",
    "GitHub Repos",
    "Learning Corner",
    "Top Products",
    "Community Pulse",
    "Closing Notes",
]


def parse_sections(master_markdown: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current: str | None = None
    lines: list[str] = []

    for line in master_markdown.splitlines():
        if line.startswith("## "):
            if current:
                sections[current] = "\n".join(lines).strip()
            current = line[3:].strip()
            lines = []
        else:
            lines.append(line)

    if current:
        sections[current] = "\n".join(lines).strip()

    return sections


def section_to_html(content: str) -> str:
    return md.markdown(content, extensions=["extra", "sane_lists", "nl2br"])


def word_count(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text or ""))


def extract_title(master_markdown: str, edition_number: int) -> str:
    sections = parse_sections(master_markdown)
    big_story = sections.get("Big Story", "").strip()
    if big_story:
        first_line = next((line.strip("# ").strip() for line in big_story.splitlines() if line.strip()), "")
        first_line = re.sub(r"\*\*|__", "", first_line)
        first_line = re.sub(r"\s+[—–-]\s+[A-Za-z0-9].{0,40}$", "", first_line)
        if first_line and "http" not in first_line.lower():
            return first_line[:110]
    return f"Week in AI — Edition #{edition_number}"


def reading_minutes(master_markdown: str) -> int:
    words = word_count(master_markdown)
    return max(1, round(words / 220))


def compute_signal_score(raw_research: dict) -> int:
    weights = {
        "arxiv": 8,
        "github": 6,
        "web": 5,
        "producthunt": 4,
        "twitter": 3,
    }
    score = 18
    for key, weight in weights.items():
        score += min(len(raw_research.get(key) or []), 8) * weight
    return max(12, min(99, score))
