from smart_learning_app import database


def save_attempt(student_id, topic, score, total_questions):
    return database.save_quiz_attempt(
        student_id,
        topic,
        score,
        total_questions
    )