import pandas as pd


def prepare_training_data(attempts):

    df = pd.DataFrame(attempts)

    # Support both SQLite and older JSON field names
    if "attempted_at" in df.columns:
        df = df.rename(columns={"attempted_at": "attempt_date"})

    required_columns = [
        "student_id",
        "topic",
        "percentage",
        "attempt_date"
    ]

    if not all(column in df.columns for column in required_columns):
        raise ValueError("Missing required quiz attempt fields.")

    df["attempt_date"] = pd.to_datetime(
        df["attempt_date"],
        format="mixed"
    )

    df = df.sort_values(
        ["student_id", "topic", "attempt_date"]
    )

    training_records = []

    grouped = df.groupby(["student_id", "topic"])

    for _, group in grouped:

        scores = group["percentage"].tolist()

        for i in range(1, len(scores)):

            history = scores[:i]

            training_records.append({
                "previous_average": sum(history) / len(history),
                "last_score": history[-1],
                "score_trend": (
                    history[-1] - history[-2]
                    if len(history) > 1 else 0
                ),
                "attempts": len(history),
                "next_score": scores[i]
            })

    return pd.DataFrame(training_records)