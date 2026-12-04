"""
Attempt persistence port (Dependency Inversion).

Quiz evaluation does not know or care whether attempts go to SQLite,
a JSON file, or an in-memory list. It depends only on `AttemptRepository`.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List


class AttemptRepository(ABC):
    """Persistence boundary for quiz attempts."""

    @abstractmethod
    def save_attempt(
        self,
        student_id: int,
        topic: str,
        score: int,
        total_questions: int,
    ):
        """Persist one attempt and return its id (implementation-specific)."""


class SqliteAttemptRepository(AttemptRepository):
    """Default implementation backed by the smart_learning_app database."""

    def save_attempt(self, student_id, topic, score, total_questions):
        from smart_learning_app import database  # deferred to avoid cycles
        return database.save_quiz_attempt(student_id, topic, score, total_questions)


class InMemoryAttemptRepository(AttemptRepository):
    """Test double used by unit tests."""

    def __init__(self) -> None:
        self.attempts: List[dict] = []

    def save_attempt(self, student_id, topic, score, total_questions):
        self.attempts.append(
            {
                "student_id": student_id,
                "topic": topic,
                "score": score,
                "total_questions": total_questions,
            }
        )
        return len(self.attempts)


def save_attempt(student_id, topic, score, total_questions):
    """Backward-compatible module-level save using the default repository."""
    return SqliteAttemptRepository().save_attempt(
        student_id, topic, score, total_questions
    )
