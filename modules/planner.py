<<<<<<< HEAD
"""
Study planner.

Design notes:
  - `PriorityStrategy` abstracts the score->priority/duration/activity rules
    (Strategy pattern), so a new grading policy is a new class, not an
    `if/elif` chain edit (Open/Closed).
  - `StudyPlanner` is the pure orchestration; no I/O, no printing.
  - The `__main__` demo is preserved at the bottom for parity with the
    original file's behavior.
"""
=======
from smart_learning_app import database
def get_priority(score):
>>>>>>> e82592d (Uploading changes)

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List


# --- Priority policy (Strategy pattern) ---------------------------------------

@dataclass(frozen=True)
class PriorityRule:
    """One score threshold mapped to its priority, minutes, and activity."""

    min_score: int
    priority: str
    minutes: int
    activity: str

    @classmethod
    def for_score(cls, score: float, rules: List["PriorityRule"]) -> "PriorityRule":
        """Return the first rule whose threshold the score is below."""
        for rule in rules:
            if score < rule.min_score:
                return rule
        return rules[-1]  # highest tier is the fallback


class PriorityStrategy(ABC):
    """Pluggable policy for mapping a score to a study plan entry."""

    @abstractmethod
    def get_rule(self, score: float) -> PriorityRule:
        """Return the plan rule that applies to the given score."""


class DefaultPriorityStrategy(PriorityStrategy):
    """Mirrors the original hardcoded thresholds exactly."""

    RULES: List[PriorityRule] = [
        PriorityRule(40, "Very High", 60, "Revise concepts and solve practice questions"),
        PriorityRule(60, "High",      45, "Revise concepts and solve practice questions"),
        PriorityRule(80, "Medium",    30, "Practice questions and revise key points"),
        PriorityRule(101, "Low",      15, "Practice questions and revise key points"),
    ]

    def get_rule(self, score: float) -> PriorityRule:
        return PriorityRule.for_score(score, self.RULES)


# --- Planner -------------------------------------------------------------------

class StudyPlanner:
    """Builds a prioritized study plan from subject scores."""

    def __init__(self, strategy: PriorityStrategy | None = None) -> None:
        self._strategy = strategy or DefaultPriorityStrategy()

    def generate_study_plan(self, subjects: List[Dict]) -> List[Dict]:
        study_plan = [
            self._build_entry(subject)
            for subject in subjects
        ]
        study_plan.sort(key=lambda item: item["score"])
        return study_plan

    def _build_entry(self, subject: Dict) -> Dict:
        score = float(subject["score"])
        rule = self._strategy.get_rule(score)

        return {
            "subject": subject["name"],
            "score": score,
            "priority": rule.priority,
            "duration": rule.minutes,
            "activity": rule.activity,
        }

def generate_and_save_study_plan(subjects, student_id, study_date):

<<<<<<< HEAD
# --- Backward-compatible module-level API --------------------------------------

def get_priority(score: float) -> str:
    return StudyPlanner().generate_study_plan(
        [{"name": "_", "score": score}]
    )[0]["priority"]


def get_study_time(score: float) -> int:
    return StudyPlanner().generate_study_plan(
        [{"name": "_", "score": score}]
    )[0]["duration"]


def generate_study_plan(subjects: List[Dict]) -> List[Dict]:
    return StudyPlanner().generate_study_plan(subjects)


# --- Self-test (preserved from original) ---------------------------------------

=======
    study_plan = generate_study_plan(subjects)

    for task in study_plan:

        database.save_study_plan(
            student_id,
            task["subject"],
            task["activity"],
            study_date
        )

    return study_plan
    
# Test the planner independently
>>>>>>> e82592d (Uploading changes)
if __name__ == "__main__":

    subjects = [
        {"name": "Python", "score": 85},
        {"name": "Machine Learning", "score": 40},
        {"name": "Computer Networks", "score": 55},
    ]

    plan = generate_study_plan(subjects)

    for task in plan:
        print("------------------------")
        print("Subject:", task["subject"])
        print("Score:", task["score"])
        print("Priority:", task["priority"])
        print("Study Time:", task["duration"], "minutes")
        print("Activity:", task["activity"])
