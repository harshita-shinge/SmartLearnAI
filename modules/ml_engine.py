"""
Performance analytics and score prediction.

Architecture:
  - AttemptRepository       -> data access
  - JsonAttemptRepository  -> legacy JSON data access
  - SqliteAttemptRepository -> shared Learnova AI database
  - PerformanceAnalyzer   -> topic analytics
  - ScorePredictor        -> ML model access
  - ProgressService       -> orchestration
"""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, List

import joblib
import pandas as pd

# --- Exceptions ---------------------------------------------------------------

class ModelNotAvailableError(Exception):
    """Raised when the performance model file is missing or unreadable."""


def normalize_topic(topic: str) -> str:
    """Normalize topic names and common aliases."""
    normalized = " ".join(
        str(topic).strip().split()
    ).casefold()

    topic_aliases = {
        "stats": "statistics",
        "stat": "statistics",
        "ml": "machine learning",
        "ai": "artificial intelligence",
        "nlp": "natural language processing",
        "cv": "computer vision",
        "dl": "deep learning",
        "nn": "neural networks",
        "rnn": "recurrent neural networks",
        "cnn": "convolutional neural networks",
        "gan": "generative adversarial networks",
        "svm": "support vector machines",
        "dt": "decision trees",
        "rf": "random forests",
        "kmeans": "k-means clustering",
        "pca": "principal component analysis",
        "lda": "linear discriminant analysis",
        "regression": "linear regression",
        "logistic": "logistic regression",
        "bayes": "bayesian methods",
        "knn": "k-nearest neighbors",
        "ensemble": "ensemble methods",
        "boosting": "gradient boosting",
        "adaboost": "adaptive boosting",
        "xgboost": "extreme gradient boosting",
        "lightgbm": "light gradient boosting machine",
        "catboost": "categorical boosting",
        "os": "operating systems",
        "db": "databases",
        "dbms": "database management systems",
        "cn": "computer networks",
        "sql": "structured query language",
        "nosql": "not only sql",
        "api": "application programming interface",
        "oop": "object-oriented programming",
        "fp": "functional programming",
        "ci": "continuous integration",
        "cd": "continuous deployment",
        "devops": "development and operations",
        "cloud": "cloud computing",
        "aws": "amazon web services",
        "azure": "microsoft azure",
        "gcp": "google cloud platform",
        "docker": "containerization",
        "kubernetes": "container orchestration",
        "mlops": "machine learning operations",
        "aiops": "artificial intelligence operations",
        "dsa": "data structures and algorithms",
        "algo": "algorithms",
        "ds": "data science",
    }

    return topic_aliases.get(normalized, normalized)

# --- Repository: data access --------------------------------------------------

class AttemptRepository(ABC):
    """Persistence boundary for quiz attempts."""

    @abstractmethod
    def get_all_attempts(self) -> List[Dict]:
        """Return recorded attempts as a list of dictionaries."""

    def get_attempts_for_student(self, student_id: int) -> List[Dict]:
        """Return attempts belonging to one student."""

        return [
            attempt
            for attempt in self.get_all_attempts()
            if str(attempt.get("student_id")) == str(student_id)
        ]

class JsonAttemptRepository(AttemptRepository):
    """Reads attempts from the legacy JSON file."""

    def __init__(
        self,
        data_file: Path | str = Path("data/quiz_attempts.json")
    ) -> None:
        self._data_file = Path(data_file)

    def get_all_attempts(self) -> List[Dict]:
        if not self._data_file.exists():
            raise FileNotFoundError(
                f"Quiz attempts file not found: {self._data_file}"
            )

        with open(self._data_file, "r", encoding="utf-8") as file:
            return json.load(file)


class SqliteAttemptRepository(AttemptRepository):
    """Reads genuine student attempts from the shared SQLite database."""

    def get_all_attempts(self) -> List[Dict]:
        from smart_learning_app import database

        connection = database.get_connection()

        try:
            rows = connection.execute("""
                SELECT
                    attempt_id,
                    student_id,
                    topic,
                    score,
                    total_questions,
                    percentage,
                    attempted_at
                FROM quiz_attempts
                WHERE typeof(student_id) = 'integer'
                ORDER BY attempted_at ASC, attempt_id ASC
            """).fetchall()

            return [dict(row) for row in rows]

        finally:
            connection.close()

    def get_attempts_for_student(self, student_id: int) -> List[Dict]:
        from smart_learning_app import database

        connection = database.get_connection()

        try:
            rows = connection.execute("""
                SELECT
                    attempt_id,
                    student_id,
                    topic,
                    score,
                    total_questions,
                    percentage,
                    attempted_at
                FROM quiz_attempts
                WHERE typeof(student_id) = 'integer'
                  AND student_id = ?
                ORDER BY attempted_at ASC, attempt_id ASC
            """, (int(student_id),)).fetchall()

            return [dict(row) for row in rows]

        finally:
            connection.close()


# --- Analytics: pure computation ---------------------------------------------

class PerformanceAnalyzer:
    """Computes topic performance, weak topics, and recommendations."""

    WEAK_THRESHOLD = 50
    REVISION_THRESHOLD = 75

    @classmethod
    def analyze_topic_performance(
        cls,
        attempts: List[Dict]
    ) -> Dict[str, Dict]:

        topic_scores = {}

        for attempt in attempts:
            topic = str(attempt["topic"]).strip()
            key = normalize_topic(topic)
            percentage = float(attempt["percentage"])

            if not key:
                continue

            if key not in topic_scores:
                topic_scores[key] = {
                    "display_name": topic,
                    "scores": []
                }

            topic_scores[key]["scores"].append(percentage)

        results = {}

        for topic_data in topic_scores.values():
            topic = topic_data["display_name"]
            scores = topic_data["scores"]
            average = sum(scores) / len(scores)

            results[topic] = {
                "average_score": round(average, 2),
                "performance": cls._classify(average),
            }

        return results

    @classmethod
    def _classify(cls, average: float) -> str:

        if average < cls.WEAK_THRESHOLD:
            return "Weak"

        if average < cls.REVISION_THRESHOLD:
            return "Needs Revision"

        return "Strong"

    @staticmethod
    def get_weak_topics(
        performance_results: Dict[str, Dict]
    ) -> List[str]:

        return [
            topic
            for topic, details in performance_results.items()
            if details["performance"] in ("Weak", "Needs Revision")
    ]


    @staticmethod
    def generate_recommendations(
        weak_topics: List[str]
    ) -> Dict[str, str]:

        return {
            topic: (
                "Revise the fundamentals and attempt another practice quiz."
            )
            for topic in weak_topics
        }

# --- Prediction: ML model access ---------------------------------------------

class ScorePredictor:
    """Loads the trained performance model and predicts the next score."""

    FEATURE_COLUMNS = [
        "previous_average",
        "last_score",
        "score_trend",
        "attempts"
    ]

    def __init__(
        self,
        model_path: Path | str = Path("models/performance_model.pkl")
    ) -> None:

        self._model_path = Path(model_path)
        self._model = None

    def predict_next_score(
        self,
        previous_average: float,
        last_score: float,
        score_trend: float,
        attempts: int,
    ) -> float:

        model = self._load_model()

        features = pd.DataFrame([
            {
                "previous_average": previous_average,
                "last_score": last_score,
                "score_trend": score_trend,
                "attempts": attempts,
            }
        ])

        prediction = model.predict(features)[0]

        return round(
            max(0.0, min(100.0, float(prediction))),
            2
        )

    def _load_model(self):

        if self._model is None:
            try:
                self._model = joblib.load(self._model_path)

            except (FileNotFoundError, OSError) as error:
                raise ModelNotAvailableError(
                    f"Performance model not found at "
                    f"'{self._model_path}'. "
                    "Run modules/train_model.py first."
                ) from error

        return self._model


# --- Orchestration service ----------------------------------------------------

class ProgressService:
    """Combines repository access, analytics and ML predictions."""

    def __init__(
        self,
        repository: AttemptRepository,
        analyzer: PerformanceAnalyzer | None = None,
    ) -> None:

        self._repository = repository
        self._analyzer = analyzer or PerformanceAnalyzer()
        self._predictor = ScorePredictor()

    def analyze_student_progress(self, student_id: int) -> Dict:

        student_attempts = (
            self._repository.get_attempts_for_student(student_id)
        )

        if not student_attempts:
            return {
                "message": "No quiz attempts found for this student."
            }

        total_score = sum(
            float(attempt["score"])
            for attempt in student_attempts
        )

        total_questions = sum(
            int(attempt["total_questions"])
            for attempt in student_attempts
        )

        overall_average = (
            round((total_score / total_questions) * 100, 2)
            if total_questions > 0
            else 0
        )

        performance = self._analyzer.analyze_topic_performance(
            student_attempts
        )

        weak_topics = self._analyzer.get_weak_topics(performance)

        recommendations = (
            self._analyzer.generate_recommendations(weak_topics)
        )
# Generate ML predictions separately for each normalized topic.

        topic_scores = {}

        for attempt in student_attempts:
            topic = str(attempt["topic"]).strip()
            key = normalize_topic(topic)

            if not key:
                continue

            if key not in topic_scores:
                topic_scores[key] = {
                    "display_name": topic,
                    "scores": []
                }

            topic_scores[key]["scores"].append(
                float(attempt["percentage"])
            )

        predicted_scores = {}

        for data in topic_scores.values():
            topic = data["display_name"]
            scores = data["scores"]
            previous_average = sum(scores) / len(scores)
            last_score = scores[-1]
            score_trend = (
                scores[-1] - scores[-2]
                if len(scores) > 1 else 0
            )

            try:
                predicted_scores[topic] = (
                    self._predictor.predict_next_score(
                        previous_average,
                        last_score,
                        score_trend,
                        len(scores),
                    )
                )
            except ModelNotAvailableError:
                predicted_scores = {}
                break

        return {
            "performance": performance,
            "overall_average": overall_average,
            "weak_topics": weak_topics,
            "recommendations": recommendations,
            "predicted_scores": predicted_scores,
        }
# ------------- Backward-compatible module-level API ------------------------------------|
def analyze_topic_performance(attempts: List[Dict]) -> Dict:
    return PerformanceAnalyzer.analyze_topic_performance(attempts)


def get_weak_topics(performance_results: Dict) -> List[str]:
    return PerformanceAnalyzer.get_weak_topics(performance_results)


def generate_recommendations(weak_topics: List[str]) -> Dict:
    return PerformanceAnalyzer.generate_recommendations(weak_topics)


def predict_next_score(
    previous_average: float,
    last_score: float,
    score_trend: float,
    attempts: int,
) -> float:

    return ScorePredictor().predict_next_score(
        previous_average,
        last_score,
        score_trend,
        attempts
    )

def analyze_student_progress(student_id: int) -> Dict:
    if isinstance(student_id, str) and not student_id.isdigit():
        repository = JsonAttemptRepository()
    else:
        repository = SqliteAttemptRepository()

    return ProgressService(repository).analyze_student_progress(student_id)
