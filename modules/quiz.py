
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

    if total > 0:
        percentage = (correct / total) * 100
    else:
        percentage = 0

    results = {
        "correct": correct,
        "incorrect": incorrect,
        "unanswered": unanswered,
        "total": total,
        "percentage": round(percentage, 2)
    }

    return results