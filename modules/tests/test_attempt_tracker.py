from modules.attempt_tracker import save_attempt

result = save_attempt(
    student_id="STU_TEST",
    topic="Python",
    score=2,
    total_questions=3
)

print("Saved attempt:")
print(result)