"""
Extractive summarization.

Single Responsibility: condense a long text into its leading sentences.
This mirrors the original heuristic (first 5 sentences) exactly.
"""

from __future__ import annotations

from core.text_utils import split_sentences


class Summarizer:
    """Produce a brief extractive summary from study notes."""

    def __init__(self, max_sentences: int = 5) -> None:
        self._max_sentences = max_sentences

    def summarize(self, text: str) -> str:
        return ". ".join(split_sentences(text)[: self._max_sentences])
