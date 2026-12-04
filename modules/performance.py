
"""
Student performance dashboard data service for Learnova AI.

Uses the shared SQLite database and ml_engine analytics.
"""

import pandas as pd

from modules.ml_engine import (
    SqliteAttemptRepository,
    ProgressService,
)


class PerformanceDashboard:

    def __init__(self):
        self.repository = SqliteAttemptRepository()
        self.progress_service = ProgressService(self.repository)

    def get_student_performance(self, student_id: int) -> dict:
        """Fetch performance analytics for one student."""

        result = self.progress_service.analyze_student_progress(
            student_id
        )

        if "message" in result:
            return result

        return result

    def get_topic_dataframe(self, student_id: int) -> pd.DataFrame:
        """Prepare topic performance data for Plotly charts."""

        result = self.get_student_performance(student_id)

        if "message" in result:
            return pd.DataFrame(
                columns=["topic", "average_score", "performance"]
            )

        records = []

        for topic, details in result["performance"].items():
            records.append({
                "topic": topic,
                "average_score": details["average_score"],
                "performance": details["performance"],
            })

        return pd.DataFrame(records)

    def get_summary(self, student_id: int) -> dict:
        """Calculate overall performance summary."""

        result = self.get_student_performance(student_id)

        if "message" in result:
            return result

        performance = result["performance"]

        scores = [
            details["average_score"]
            for details in performance.values()
        ]

        return {
            "topics_attempted": len(performance),
            "overall_average": round(
                sum(scores) / len(scores), 2
            ) if scores else 0,
            "strong_topics": [
                topic for topic, details in performance.items()
                if details["performance"] == "Strong"
            ],
            "weak_topics": result["weak_topics"],
            "recommendations": result["recommendations"],
        }


def get_student_performance(student_id: int) -> dict:
    """Backward-compatible module-level function."""

    return PerformanceDashboard().get_student_performance(
        student_id
    )
