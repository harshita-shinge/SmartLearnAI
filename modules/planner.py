
def get_priority(score):

    if score < 40:
        return "Very High"

    elif score < 60:
        return "High"

    elif score < 80:
        return "Medium"

    else:
        return "Low"


def get_study_time(score):

    if score < 40:
        return 60

    elif score < 60:
        return 45

    elif score < 80:
        return 30

    else:
        return 15


def generate_study_plan(subjects):

    study_plan = []

    for subject in subjects:

        score = float(subject["score"])

        priority = get_priority(score)
        duration = get_study_time(score)

        study_plan.append({

            "subject": subject["name"],
            "score": score,
            "priority": priority,
            "duration": duration,
            "activity": (
                "Revise concepts and solve practice questions"
                if score < 60
                else "Practice questions and revise key points"
            )

        })

    study_plan.sort(
        key=lambda item: item["score"]
    )

    return study_plan


# Test the planner independently
if __name__ == "__main__":

    subjects = [
        {"name": "Python", "score": 85},
        {"name": "Machine Learning", "score": 40},
        {"name": "Computer Networks", "score": 55}
    ]

    plan = generate_study_plan(subjects)

    for task in plan:

        print("------------------------")
        print("Subject:", task["subject"])
        print("Score:", task["score"])
        print("Priority:", task["priority"])
        print("Study Time:", task["duration"], "minutes")
        print("Activity:", task["activity"])
