"""
Study planner.

Uses the Strategy pattern for score-based study priorities
and supports saving generated plans to the SQLite database.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List

from smart_learning_app import database


# --- Priority policy ---------------------------------------------------------

@dataclass(frozen=True)
class PriorityRule:
    """One score threshold mapped to priority, minutes, and activity."""

    min_score: int
    priority: str
    minutes: int
    activity: str

    @classmethod
    def for_score(
        cls, score: float, rules: List["PriorityRule"]
    ) -> "PriorityRule":
        for rule in rules:
            if score < rule.min_score:
                return rule
        return rules[-1]


class PriorityStrategy(ABC):
    """Abstract strategy for determining study priority."""

    @abstractmethod
    def get_rule(self, score: float) -> PriorityRule:
        pass


class DefaultPriorityStrategy(PriorityStrategy):
    """Default score-based study priority strategy."""

    RULES: List[PriorityRule] = [
        PriorityRule(
            40, "Very High", 60,
            "Revise concepts and solve practice questions"
        ),
        PriorityRule(
            60, "High", 45,
            "Revise concepts and solve practice questions"
        ),
        PriorityRule(
            80, "Medium", 30,
            "Practice questions and revise key points"
        ),
        PriorityRule(
            101, "Low", 15,
            "Practice questions and revise key points"
        ),
    ]

    def get_rule(self, score: float) -> PriorityRule:
        return PriorityRule.for_score(score, self.RULES)


# --- Planner ------------------------------------------------------------------

class StudyPlanner:
    """Generate study plans using a priority strategy."""

    def __init__(
        self, strategy: PriorityStrategy | None = None
    ) -> None:
        self._strategy = strategy or DefaultPriorityStrategy()

    def generate_study_plan(
        self, subjects: List[Dict]
    ) -> List[Dict]:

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


# --- Backward-compatible module-level API ------------------------------------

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


# --- Database integration -----------------------------------------------------

def generate_and_save_study_plan(
    subjects, student_id, study_date
):
    """Generate a study plan and save its tasks to the database."""

    study_plan = generate_study_plan(subjects)

    for task in study_plan:
        database.save_study_plan(
            student_id,
            task["subject"],
            task["activity"],
            study_date,
        )

    return study_plan


# --- Self-test ----------------------------------------------------------------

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
