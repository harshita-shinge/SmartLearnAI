
import json
from pathlib import Path
import joblib
import pandas as pd

def analyze_topic_performance(attempts):

    topic_scores = {}

    for attempt in attempts:

        topic = attempt["topic"]
        score = attempt["percentage"]

        if topic not in topic_scores:
            topic_scores[topic] = []

        topic_scores[topic].append(score)

    results = {}

    for topic, scores in topic_scores.items():

        average = sum(scores) / len(scores)

        if average < 50:
            performance = "Weak"

        elif average < 75:
            performance = "Needs Revision"

        else:
            performance = "Strong"

        results[topic] = {
            "average_score": round(average, 2),
            "performance": performance
        }

    return results


def get_weak_topics(performance_results):

    weak_topics = []

    for topic, details in performance_results.items():

        if details["performance"] == "Weak":
            weak_topics.append(topic)

    return weak_topics


def generate_recommendations(weak_topics):

    recommendations = {}

    for topic in weak_topics:

        recommendations[topic] = (
            "Revise the fundamentals and attempt another practice quiz."
        )

    return recommendations

def predict_next_score(previous_average, last_score, score_trend, attempts):

    model = joblib.load("models/performance_model.pkl")

    student_data = pd.DataFrame([{
        "previous_average": previous_average,
        "last_score": last_score,
        "score_trend": score_trend,
        "attempts": attempts
    }])

    prediction = model.predict(student_data)[0]

    prediction = max(0, min(100, prediction))

    return round(float(prediction), 2)

def analyze_student_progress(student_id):

    data_file = Path("data/quiz_attempts.json")

    with open(data_file, "r") as file:
        attempts = json.load(file)

    student_attempts = [
        attempt for attempt in attempts
        if attempt["student_id"] == student_id
    ]

    if not student_attempts:
        return {"message": "No quiz attempts found for this student."}

    performance = analyze_topic_performance(student_attempts)

    weak_topics = get_weak_topics(performance)

    recommendations = generate_recommendations(weak_topics)

    return {
        "performance": performance,
        "weak_topics": weak_topics,
        "recommendations": recommendations
    }