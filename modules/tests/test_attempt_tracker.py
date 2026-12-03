from modules.attempt_tracker import save_attempt

result = save_attempt(
    student_id="STU_TEST",
    topic="Python",
    percentage=85
)

print("Saved attempt:")
print(result)