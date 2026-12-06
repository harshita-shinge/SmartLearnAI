from flask import Flask, jsonify, request
from flask_cors import CORS
from smart_learning_app import database

app = Flask(__name__)

CORS(app)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Learnova AI API is running!"
    })
@app.route("/api/student/<email>", methods=["GET"])
def get_student(email):

    student = database.get_student_by_email(email)

    if student:
        return jsonify({
            "id": student["id"],
            "name": student["name"],
            "email": student["email"],
            "age": student["age"],
            "course": student["course"],
            "mobile_number": student["mobile_number"],
            "class_year": student["class_year"],
            "stream": student["stream"],
            "institution": student["institution"],
            "roll_number": student["roll_number"],
            "date_of_birth": student["date_of_birth"]
        })

    return jsonify({"error": "Student not found"}), 404
@app.route("/api/student/<int:student_id>", methods=["PUT"])
def update_student(student_id):

    data = request.get_json() or {}

    if not data.get("name"):
        return jsonify({"error": "Full name is required"}), 400

    result = database.update_student_profile(student_id, data)

    if result:
        return jsonify({
            "message": "Student profile updated successfully"
        }), 200

    return jsonify({
        "error": "Student not found or profile update failed"
    }), 404
@app.route("/api/study-plans/<int:student_id>", methods=["GET"])
def get_study_plans(student_id):

    plans = database.get_study_plans(student_id)

    return jsonify([dict(plan) for plan in plans])


@app.route("/api/study-plans", methods=["POST"])
def add_study_plan():

    data = request.get_json()

    student_id = data.get("student_id")
    subject = data.get("subject")
    task = data.get("task")
    study_date = data.get("study_date")

    if not all([student_id, subject, task, study_date]):
        return jsonify({"error": "All fields are required"}), 400

    result = database.save_study_plan(
        student_id,
        subject,
        task,
        study_date
    )

    if result:
        return jsonify({"message": "Study plan saved successfully"}), 201

    return jsonify({"error": "Unable to save study plan"}), 500
@app.route("/api/study-plans/<int:plan_id>", methods=["PUT"])
def update_study_plan(plan_id):

    data = request.get_json() or {}

    # Update task status
    if "status" in data and not any(
        key in data for key in ["task", "subject", "study_date"]
    ):
        status = data.get("status")

        if status not in ["Pending", "Completed"]:
            return jsonify({"error": "Invalid status"}), 400

        result = database.update_study_plan_status(
            plan_id,
            status
        )

    # Update task details
    else:
        task = data.get("task")
        subject = data.get("subject")
        study_date = data.get("study_date")

        if not task or not subject or not study_date:
            return jsonify({"error": "Task, subject and date are required"}), 400

        result = database.update_study_plan(
            plan_id,
            subject,
            task,
            study_date
        )

    if result:
        return jsonify({"message": "Study plan updated successfully"})

    return jsonify({"error": "Unable to update study plan"}), 500

@app.route("/api/study-plans/<int:plan_id>", methods=["DELETE"])
def delete_study_plan(plan_id):

    result = database.delete_study_plan(plan_id)

    if result:
        return jsonify({"message": "Study plan deleted successfully"})

    return jsonify({"error": "Unable to delete study plan"}), 500
if __name__ == "__main__":
    app.run(debug=True, port=5000)