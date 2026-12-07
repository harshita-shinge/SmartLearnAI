
from flask import Flask, jsonify, request
from flask_cors import CORS
from smart_learning_app import database
from modules.tutor import ask_from_pdf, ask_general_tutor
from modules.pdf_processor import extract_pdf_text, create_chunks
from uuid import uuid4
from io import BytesIO

app = Flask(__name__)
CORS(app)

app.config["MAX_CONTENT_LENGTH"] = 15 * 1024 * 1024

# Temporary storage for uploaded PDF notes
uploaded_pdfs = {}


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
    data = request.get_json() or {}

    student_id = data.get("student_id")
    subject = data.get("subject")
    task = data.get("task")
    study_date = data.get("study_date")

    if not all([student_id, subject, task, study_date]):
        return jsonify({"error": "All fields are required"}), 400

    result = database.save_study_plan(
        student_id, subject, task, study_date
    )

    if result:
        return jsonify({
            "message": "Study plan saved successfully"
        }), 201

    return jsonify({"error": "Unable to save study plan"}), 500


@app.route("/api/study-plans/<int:plan_id>", methods=["PUT"])
def update_study_plan(plan_id):
    data = request.get_json() or {}

    if "status" in data and not any(
        key in data for key in ["task", "subject", "study_date"]
    ):
        status = data.get("status")

        if status not in ["Pending", "Completed"]:
            return jsonify({"error": "Invalid status"}), 400

        result = database.update_study_plan_status(plan_id, status)

    else:
        task = data.get("task")
        subject = data.get("subject")
        study_date = data.get("study_date")

        if not task or not subject or not study_date:
            return jsonify({
                "error": "Task, subject and date are required"
            }), 400

        result = database.update_study_plan(
            plan_id, subject, task, study_date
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


# PDF Upload API
@app.route("/api/upload-pdf", methods=["POST"])
def upload_pdf():
    uploaded_file = request.files.get("file")

    if not uploaded_file:
        return jsonify({
            "success": False,
            "message": "Please select a PDF file."
        }), 400

    if not uploaded_file.filename.lower().endswith(".pdf"):
        return jsonify({
            "success": False,
            "message": "Only PDF files are allowed."
        }), 400

    try:
        pdf_file = BytesIO(uploaded_file.read())
        pages = extract_pdf_text(pdf_file)
        chunks = create_chunks(pages)

        pdf_id = str(uuid4())
        uploaded_pdfs[pdf_id] = chunks

        return jsonify({
            "success": True,
            "pdf_id": pdf_id,
            "filename": uploaded_file.filename,
            "message": "PDF uploaded successfully."
        }), 200

    except ValueError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 400

    except Exception as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500


# AI Tutor API
@app.route("/api/ask", methods=["POST"])
def ask_ai():
    data = request.get_json() or {}

    question = data.get("question", "").strip()
    pdf_id = data.get("pdf_id")

    if not question:
        return jsonify({
            "success": False,
            "message": "Please enter your question."
        }), 400

    try:
        if pdf_id:
            chunks = uploaded_pdfs.get(pdf_id)

            if chunks is None:
                return jsonify({
                    "success": False,
                    "message": "PDF not found. Please upload it again."
                }), 404

            answer = ask_from_pdf(question, chunks)

        else:
            answer = ask_general_tutor(question)

        return jsonify({
            "success": True,
            "answer": answer
        }), 200

    except Exception as error:
        app.logger.exception("AI Tutor error")

        return jsonify({
            "success": False,
            "message": "AI service error. Please check your Gemini configuration."
        }), 500


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "success": False,
        "message": "PDF size must be below 15 MB."
    }), 413


if __name__ == "__main__":
    app.run(debug=True, port=5000)
