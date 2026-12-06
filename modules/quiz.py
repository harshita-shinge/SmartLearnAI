"""
Quiz evaluation.

Single Responsibility split:
  - `QuizEvaluator`       = pure grading math (no I/O)
  - `QuizAttemptRecorder` = persistence orchestration (I/O)

`evaluate_quiz` and `evaluate_and_save_quiz` remain as thin module-level
wrappers so all existing imports and tests keep working unchanged.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from modules.attempt_tracker import (
    AttemptRepository,
    SqliteAttemptRepository,
)


# --- Result model -----------------------------------------------------------

@dataclass(frozen=True)
class QuizResult:
    """Immutable outcome of grading one quiz submission."""

    correct: int
    incorrect: int
    unanswered: int
    total: int

    @property
    def percentage(self) -> float:
        return round((self.correct / self.total) * 100 if self.total else 0, 2)

    def as_dict(self) -> Dict:
        return {
            "correct": self.correct,
            "incorrect": self.incorrect,
            "unanswered": self.unanswered,
            "total": self.total,
            "percentage": self.percentage,
        }


# --- Pure grading logic (no I/O) --------------------------------------------

class QuizEvaluator:
    """Grades a quiz submission against its answer key."""

    def evaluate(
        self,
        questions: List[Dict],
        student_answers: Dict[int, str],
    ) -> QuizResult:
        correct = incorrect = unanswered = 0

        for index, question in enumerate(questions):
            correct_answer = question["correct_answer"]
            student_answer = student_answers.get(index)

            if student_answer is None:
                unanswered += 1
            elif student_answer == correct_answer:
                correct += 1
            else:
                incorrect += 1

        return QuizResult(
            correct=correct,
            incorrect=incorrect,
            unanswered=unanswered,
            total=len(questions),
        )


# --- Persistence orchestration ----------------------------------------------

class QuizAttemptRecorder:
    """Grades a quiz, then saves the attempt and individual responses."""

    def __init__(self, repository: AttemptRepository) -> None:
        self._repository = repository

    def evaluate_and_save(
        self,
        questions: List[Dict],
        student_answers: Dict[int, str],
        student_id: int,
        topic: str,
    ) -> QuizResult:

        result = QuizEvaluator().evaluate(questions, student_answers)

        if result.total > 0:
            responses = []

            for index, question in enumerate(questions):
                selected_answer = student_answers.get(index)

                responses.append({
                    "question_id": index,
                    "selected_answer": selected_answer,
                    "is_correct": (
                        selected_answer is not None
                        and selected_answer == question["correct_answer"]
                    ),
                })

            self._repository.save_attempt(
                student_id,
                topic,
                result.correct,
                result.total,
                responses=responses,
            )

        return result


# --- Backward-compatible module-level API ------------------------------------

def evaluate_quiz(questions: List[Dict], student_answers: Dict[int, str]) -> Dict:
    """Grade a quiz submission and return a plain-dict result."""
    return QuizEvaluator().evaluate(questions, student_answers).as_dict()


def evaluate_and_save_quiz(
    questions: List[Dict],
    student_answers: Dict[int, str],
    student_id: int,
    topic: str,
) -> Dict:
    """Grade, persist the attempt, and return a plain-dict result."""
    result = QuizAttemptRecorder(SqliteAttemptRepository()).evaluate_and_save(
        questions, student_answers, student_id, topic
    )
    return result.as_dict()
