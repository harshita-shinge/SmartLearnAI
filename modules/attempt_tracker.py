import json
from pathlib import Path
from datetime import datetime


def save_attempt(student_id, topic, percentage):

    data_file = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "quiz_attempts.json"
    )

    data_file.parent.mkdir(parents=True, exist_ok=True)

    if not 0 <= percentage <= 100:
        raise ValueError("Percentage must be between 0 and 100.")

    if data_file.exists():
        with open(data_file, "r") as file:
            attempts = json.load(file)
    else:
        attempts = []

    new_attempt = {
        "student_id": student_id,
        "topic": topic,
        "percentage": percentage,
        "attempt_date": datetime.now().isoformat()
    }

    attempts.append(new_attempt)

    with open(data_file, "w") as file:
        json.dump(attempts, file, indent=4)

    return new_attempt