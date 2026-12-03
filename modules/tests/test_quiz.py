
from modules.quiz import evaluate_and_save_quiz

questions = [

    {
        "question": "What is Python?",
        "options": ["Language", "Database", "Browser", "OS"],
        "correct_answer": "A"
    },

    {
        "question": "Which keyword defines a function?",
        "options": ["function", "def", "create", "fun"],
        "correct_answer": "B"
    },

    {
        "question": "Which algorithm is used for clustering?",
        "options": ["K-Means", "Linear Regression", "Naive Bayes", "None"],
        "correct_answer": "A"
    }

]

student_answers = {
    0: "A",
    1: "B",
    2: "C"
}

result = evaluate_and_save_quiz(
    questions=questions,
    student_answers=student_answers,
    student_id="STU_TEST",
    topic="Python"
)

print("QUIZ RESULTS")
print("------------------")

print("Correct:", result["correct"])
print("Incorrect:", result["incorrect"])
print("Unanswered:", result["unanswered"])
print("Total:", result["total"])
print("Percentage:", result["percentage"], "%")