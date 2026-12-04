"""
Text utilities shared by the summarizer and the QA engine.

These are pure functions with no framework or I/O dependencies,
which keeps them trivially unit-testable.
"""

from __future__ import annotations

from typing import List


def split_sentences(text: str) -> List[str]:
    """
    Split raw text into non-empty sentences.

    Used as a shared normalization step so the summarizer and the
    QA engine always operate on the same sentence representation.
    """
    normalized = text.replace("\n", " ")
    return [s.strip() for s in normalized.split(".") if s.strip()]


def tokenize_words(text: str) -> List[str]:
    """
    Extract lowercase, punctuation-stripped keywords longer than 2 chars.
    """
    return [
        word.lower().strip(".,?!")
        for word in text.split()
        if len(word) > 2
    ]
