from modules.attempt_tracker import save_attempt


def evaluate_quiz(questions, student_answers):

    correct = 0
    incorrect = 0
    unanswered = 0

    for index, question in enumerate(questions):

        correct_answer = question["correct_answer"]
        student_answer = student_answers.get(index)

        if student_answer is None:
            unanswered += 1

        elif student_answer == correct_answer:
            correct += 1

        else:
            incorrect += 1

    total = len(questions)

    percentage = (correct / total) * 100 if total > 0 else 0

    results = {
        "correct": correct,
        "incorrect": incorrect,
        "unanswered": unanswered,
        "total": total,
        "percentage": round(percentage, 2)
    }

    return results

def evaluate_and_save_quiz(
    questions,
    student_answers,
    student_id,
    topic
):
    results = evaluate_quiz(questions, student_answers)

    if results["total"] > 0:
        save_attempt(
            student_id,
            topic,
            results["correct"],
            results["total"]
        )

    return results