"""
Keyword-matching question answering over extracted notes.

Single Responsibility: given a question and a text corpus,
return the most relevant sentences (or a "not found" fallback).
Completely framework-agnostic and unit-testable.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from core.text_utils import split_sentences, tokenize_words


class NotesQaEngine:
    """Retrieval-based QA over a block of notes text."""

    def __init__(self, notes_text: str, max_answer_sentences: int = 3) -> None:
        self._sentences: List[str] = split_sentences(notes_text)
        self._max_answer_sentences = max_answer_sentences

    def answer(self, question: str) -> str:
        keywords = tokenize_words(question)

        if not keywords:
            return self._not_found_message()

        scored = [
            (score, sentence)
            for sentence in self._sentences
            if (score := self._score_sentence(sentence, keywords)) > 0
        ]

        if not scored:
            return self._not_found_message()

        scored.sort(key=lambda item: item[0], reverse=True)

        return " ".join(
            sentence for _, sentence in scored[: self._max_answer_sentences]
        )

    @staticmethod
    def _score_sentence(sentence: str, keywords: List[str]) -> int:
        lowered = sentence.lower()
        return sum(1 for word in keywords if word in lowered)

    def _not_found_message(self) -> str:
        return "Answer not found in your PDF notes."


class ChatSession:
    """In-memory conversation state (kept out of UI code)."""

    def __init__(self) -> None:
        self._messages: List[Dict[str, str]] = []

    def add(self, question: str, answer: str) -> None:
        self._messages.append({"question": question, "answer": answer})

    @property
    def messages(self) -> List[Dict[str, str]]:
        return list(self._messages)

    def clear(self) -> None:
        self._messages = []
