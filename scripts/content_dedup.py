"""Conservative subject-level duplicate detection for scheduled short posts.

This module is intentionally dependency-free so the publishing workflow can run
its checks in a clean GitHub Actions environment.
"""
from __future__ import annotations

import re
from difflib import SequenceMatcher
from html import unescape

_PREFIX = re.compile(
    r"^(?:quick security tip|cybersecurity reminder|security habit to try|"
    r"small step, stronger security)\s*:\s*",
    re.IGNORECASE,
)
_TAGS = re.compile(r"<[^>]+>")
_WORDS = re.compile(r"[a-z0-9]+")


def normalize_subject(value: str) -> str:
    """Normalize article titles/topics, including generated editorial prefixes."""
    text = unescape(_TAGS.sub(" ", str(value or ""))).lower()
    text = re.sub(r"\s+", " ", text).strip()
    text = _PREFIX.sub("", text)
    return " ".join(_WORDS.findall(text))


def _similarity(left: str, right: str) -> tuple[float, float]:
    """Return sequence and token-overlap similarity scores."""
    sequence_score = SequenceMatcher(None, left, right).ratio()
    left_words = set(left.split())
    right_words = set(right.split())
    union = left_words | right_words
    token_score = len(left_words & right_words) / len(union) if union else 1.0
    return sequence_score, token_score


def find_duplicate_subject(
    candidate: str,
    published_topics: set[str],
    *,
    candidate_group: str = "",
    published_groups: set[str] | None = None,
) -> str | None:
    """Return a reason when a candidate repeats an existing subject.

    Exact normalized matches and curated topic-group matches are definitive.
    Fuzzy matching is deliberately conservative to avoid blocking genuinely
    distinct articles that happen to share a category or a common word.
    """
    candidate_key = normalize_subject(candidate)
    if not candidate_key:
        return "empty subject"

    if candidate_key in published_topics:
        return "same normalized topic/title is already in the published history"

    if candidate_group and published_groups and candidate_group in published_groups:
        return f"topic group '{candidate_group}' is already represented"

    for previous in published_topics:
        previous_key = normalize_subject(previous)
        if not previous_key or previous_key == candidate_key:
            continue
        sequence_score, token_score = _similarity(candidate_key, previous_key)
        if sequence_score >= 0.90 or (
            min(len(candidate_key.split()), len(previous_key.split())) >= 3
            and token_score >= 0.82
        ):
            return f"near-duplicate of existing subject '{previous}'"

    return None
