"""
Page renderers for Learnova AI.

Each page is a self-contained function taking the logged-in student,
so adding a page means writing one function and registering it —
no more elif chain in the router (Open/Closed).
"""


from __future__ import annotations

from modules.performance import PerformanceDashboard

import streamlit as st

import plotly.express as px

from modules.quiz import evaluate_and_save_quiz
from modules.quiz_generator import generate_quiz, QuizGenerationError
from modules.pdf_processor import extract_pdf_text, PdfProcessingError

from modules.rag_chatbot_service import (
    process_pdf,
    retrieve_information,
    generate_ai_response,
    generate_summary,
)

from smart_learning_app import database
from datetime import date
from modules.planner import generate_study_plan
import re
import hashlib

# --- Dashboard -----------------------------------------------------------------

def is_topic_relevant(topic: str, notes: str) -> bool:
    """Check whether uploaded notes contain enough topic-related keywords."""
    stop_words = {
        "the", "and", "for", "with", "from", "into",
        "about", "what", "how", "introduction", "basics",
    }

    topic_words = set(re.findall(r"[a-z0-9]+", topic.casefold()))
    topic_words -= stop_words

    if not topic_words:
        return True

    notes_words = set(re.findall(r"[a-z0-9]+", notes.casefold()))

    matching_words = topic_words.intersection(notes_words)
    required_matches = max(1, (len(topic_words) + 1) // 2)

    return len(matching_words) >= required_matches

def render_dashboard(student):
    st.title("Student Dashboard")
    st.subheader(f"Welcome back, {student['name']}!")
    st.write("Your Personalized Smart Learning Companion")

    dashboard = PerformanceDashboard()
    summary = dashboard.get_summary(student["id"])
    attempts = database.get_quiz_attempts(student["id"])

    # Summary metrics
    if "message" in summary:
        overall_average = 0
        strong_topics = 0
        weak_topics = 0
    else:
        overall_average = summary["overall_average"]
        strong_topics = len(summary["strong_topics"])
        weak_topics = len(summary["weak_topics"])

    st.subheader("Your Learning Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Overall Average", f"{overall_average}%")
    col2.metric("Quizzes Completed", len(attempts))
    col3.metric("Strong Topics", strong_topics)
    col4.metric("Topics to Improve", weak_topics)

    st.divider()

    # Recent quiz activity
    st.subheader("Recent Quiz Activity")

    if not attempts:
        st.info(
            "You haven't attempted any quizzes yet. "
            "Generate your first quiz to start tracking your progress!"
        )
    else:
        recent_activity = [
            {
                "Date": attempt["attempted_at"],
                "Topic": attempt["topic"],
                "Score": f"{attempt['score']}/{attempt['total_questions']}",
                "Percentage": f"{attempt['percentage']}%",
            }
            for attempt in attempts[:5]
        ]

        st.dataframe(
            recent_activity,
            hide_index=True,
            width="stretch",
        )

        # Score progression
        st.subheader("Your Score Progression")

        chronological_attempts = list(reversed(attempts))

        chart_data = [
            {
                "Attempt": index + 1,
                "Topic": attempt["topic"],
                "Score": attempt["percentage"],
            }
            for index, attempt in enumerate(chronological_attempts)
        ]

        figure = px.line(
            chart_data,
            x="Attempt",
            y="Score",
            markers=True,
            color_discrete_sequence=["#9475ff"],
            hover_data=["Topic"],
            range_y=[0, 100],
            labels={
                "Score": "Score (%)",
                "Attempt": "Quiz Attempt",
            },
        )

        figure.update_layout(
            plot_bgcolor="#11182c",
            paper_bgcolor="#11182c",
            font_color="#f4f4ff",
            yaxis=dict(gridcolor="#29314a"),
            xaxis=dict(gridcolor="#29314a"),
        )

        st.plotly_chart(figure, width="stretch")

    st.divider()
    st.subheader("Continue Learning")
    st.write(
        "Use the sidebar to generate quizzes, "
        "explore learning materials and review your performance."
    )

# --- My Profile -----------------------------------------------------------------

def render_profile(student):
    st.title("👤 My Student Profile")
    st.write("Update your personal and academic information.")

    with st.form("profile_form"):
        st.subheader("Personal Information")

        name = st.text_input("Full Name", value=student.get("name") or "")
        st.text_input(
            "Email Address",
            value=student.get("email") or "",
            disabled=True,
        )
        mobile = st.text_input(
            "Mobile Number", value=student.get("mobile_number") or ""
        )
        age = st.text_input("Age", value=str(student.get("age") or ""))
        dob = st.text_input(
            "Date of Birth (DD-MM-YYYY)",
            value=student.get("date_of_birth") or "",
        )

        st.subheader("Academic Information")

        class_year = st.text_input(
            "Class / Year", value=student.get("class_year") or ""
        )
        stream = st.text_input("Stream", value=student.get("stream") or "")
        course = st.text_input(
            "Course / Branch", value=student.get("course") or ""
        )
        institution = st.text_input(
            "College / School Name", value=student.get("institution") or ""
        )
        roll_number = st.text_input(
            "Roll Number", value=student.get("roll_number") or ""
        )

        submitted = st.form_submit_button("Save Profile")

    if not submitted:
        return

    if not name.strip():
        st.error("Please enter your full name.")
        return

    if age.strip() and not age.strip().isdigit():
        st.error("Please enter a valid age.")
        return

    updated_student = database.update_student_profile(
        student["id"],
        name.strip(),
        int(age) if age.strip() else None,
        course.strip(),
        mobile.strip(),
        class_year.strip(),
        stream.strip(),
        institution.strip(),
        roll_number.strip(),
        dob.strip(),
    )

    if updated_student:
        st.session_state.logged_in_student = dict(updated_student)
        st.success("Profile updated successfully!")
    else:
        st.error("Unable to update profile.")


# --- Placeholder pages ------------------------------------------------------------

def render_ai_tutor(student):
    st.title("🤖 Learnova AI Tutor")
    st.write("Your personal AI learning assistant.")

    student_id = student["id"]

    # Unique session keys for each student
    prefix = f"rag_{student_id}_"
    history_key = prefix + "history"
    pdf_hash_key = prefix + "pdf_hash"
    pdf_text_key = prefix + "pdf_text"
    chunks_key = prefix + "chunks"
    index_key = prefix + "index"
    summary_key = prefix + "summary"

    if history_key not in st.session_state:
        st.session_state[history_key] = []

    # PDF upload
    st.subheader("📄 Upload Your Study Notes")

    uploaded_file = st.file_uploader(
        "Upload a PDF to chat with your notes",
        type=["pdf"],
        key=f"rag_uploader_{student_id}",
    )

    if uploaded_file is not None:
        pdf_bytes = uploaded_file.getvalue()
        current_hash = hashlib.sha256(pdf_bytes).hexdigest()

        if st.session_state.get(pdf_hash_key) != current_hash:
            try:
                with st.spinner("Processing your PDF..."):
                    pdf_text, chunks, index = process_pdf(pdf_bytes)

                st.session_state[pdf_hash_key] = current_hash
                st.session_state[pdf_text_key] = pdf_text
                st.session_state[chunks_key] = chunks
                st.session_state[index_key] = index
                st.session_state[history_key] = []
                st.session_state[summary_key] = ""

                st.success("PDF processed successfully!")

            except Exception as error:
                st.error(f"Unable to process PDF: {error}")

    pdf_uploaded = (
        pdf_hash_key in st.session_state
        and chunks_key in st.session_state
        and index_key in st.session_state
    )

    if pdf_uploaded:
        st.success("Your study notes are ready!")

        if st.button("Generate PDF Summary"):
            try:
                with st.spinner("Generating your summary..."):
                    summary = generate_summary(
                        st.session_state[pdf_text_key]
                    )

                st.session_state[summary_key] = summary

            except Exception as error:
                st.error(f"Summary generation failed: {error}")

        if st.session_state.get(summary_key):
            st.subheader("📚 Your Notes Summary")
            st.markdown(st.session_state[summary_key])

    st.divider()

    # Display previous conversation
    st.subheader("💬 Chat with Learnova AI")

    st.markdown(
    """
    <style>
    [data-testid="stChatInput"] textarea {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        caret-color: #ffffff !important;
        background-color: #151e35 !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #b8bfd4 !important;
        -webkit-text-fill-color: #b8bfd4 !important;
        opacity: 1 !important;
    }

    [data-testid="stChatInput"] {
        border-color: #9475ff !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

    for message in st.session_state[history_key]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Accept a new question
    question = st.chat_input("Ask me anything...")

    if question:
        try:
            with st.spinner("Learnova AI is thinking..."):

                if pdf_uploaded:
                    context = retrieve_information(
                        question,
                        st.session_state[chunks_key],
                        st.session_state[index_key],
                 )
                else:
                    context = ""

                history = st.session_state[history_key]

                answer = generate_ai_response(
                    question=question,
                    context=context,
                    history=history,
                    pdf_uploaded=pdf_uploaded,
                )

            st.session_state[history_key].append(
                {"role": "user", "content": question}
            )

            st.session_state[history_key].append(
                {"role": "assistant", "content": answer}
            )


            st.rerun()

        except Exception as error:
            st.error(f"Unable to generate a response: {error}")

def render_study_materials(student):

    st.title("📚 Study Materials")
    st.write("Upload your PDF notes to generate AI-powered quizzes.")

    uploaded_file = st.file_uploader(
        "Upload your study notes (PDF)",
        type=["pdf"],
        key="study_material_pdf",
    )

    if uploaded_file is not None:
        try:
            with st.spinner("Extracting text from your PDF..."):
                pdf_pages = extract_pdf_text(uploaded_file)

            st.session_state["pdf_pages"] = pdf_pages
            st.session_state["pdf_filename"] = uploaded_file.name

            st.success(f"Successfully processed: {uploaded_file.name}")

        except PdfProcessingError as error:
            st.error(str(error))

    # Display the saved PDF, even after navigating between pages.
    pdf_pages = st.session_state.get("pdf_pages", [])
    pdf_filename = st.session_state.get("pdf_filename", "")

    if pdf_pages:
        st.subheader(f"📄 {pdf_filename}")

        total_pages = len(pdf_pages)
        total_characters = sum(
            len(page.get("text", "")) for page in pdf_pages
        )

        col1, col2 = st.columns(2)
        col1.metric("Pages Extracted", total_pages)
        col2.metric("Characters Extracted", total_characters)

        with st.expander("Preview extracted text"):
            for page in pdf_pages[:3]:
                st.markdown(f"**Page {page['page']}**")
                st.write(page["text"][:1000])

        st.info(
            "Your notes are ready. Open Quiz Generator "
            "to generate questions from them."
        )
    else:
        st.info("Upload a PDF to get started.")
def render_study_planner(student):
    st.title("📅 Personalized Study Planner")
    st.write("Plan your study sessions and improve your weak subjects.")

    student_id = student["id"]

    st.subheader("➕ Add Study Task")

    with st.form("study_plan_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        subject = col1.text_input("Subject Name")
        study_date = col2.date_input(
            "Study Date",
            min_value=date.today()
        )
        task = st.text_input("What do you want to study?")

        submitted = st.form_submit_button("Save Study Task")

    if submitted:
        if not subject.strip() or not task.strip():
            st.error("Please enter both subject and task.")
        else:
            database.add_study_plan(
                student_id,
                subject.strip(),
                task.strip(),
                study_date.isoformat()
            )
            st.success("Study task saved successfully!")
            st.rerun()

    st.divider()

    st.subheader("🎯 Recommended Study Plan")

    dashboard = PerformanceDashboard()
    performance = dashboard.get_student_performance(student_id)

    if "message" in performance:
        st.info(
            "Attempt a quiz first to receive personalized "
            "recommendations based on your performance."
        )
    else:
        subjects = [
            {
                "name": topic,
                "score": details["average_score"]
            }
            for topic, details in performance["performance"].items()
        ]

        recommendations = generate_study_plan(subjects)

        for item in recommendations:
            with st.container(border=True):
                st.markdown(f"### 📚 {item['subject']}")

                col1, col2, col3 = st.columns(3)

                col1.metric("Quiz Score", f"{item['score']}%")
                col2.metric("Priority", item["priority"])
                col3.metric("Study Duration", f"{item['duration']} min")

                st.write("**Recommended Activity:**")
                st.write(item["activity"])

    st.divider()

    st.subheader("📋 My Saved Study Tasks")

    saved_plans = database.get_study_plans(student_id)

    if saved_plans:
        for plan in saved_plans:
            with st.container(border=True):
                st.markdown(f"**{plan['subject']}**")
                st.write(f"Task: {plan['task']}")
                st.write(f"Study Date: {plan['study_date']}")
                st.write(f"Status: {plan['status']}")
    else:
        st.info("You haven't added any study tasks yet.")


# --- Quiz Generator -----------------------------------------------------------------

def render_quiz_review(questions, student_answers):
    st.subheader("📝 Detailed Answer Review")

    for index, question in enumerate(questions):
        selected_answer = student_answers.get(index)
        correct_answer = question["correct_answer"]

        with st.container(border=True):
            st.markdown(
                f"### Q{index + 1}. {question['question']}"
            )

            if selected_answer is None:
                st.warning("Not Answered")
                st.write("Your Answer: Not answered")

            elif selected_answer == correct_answer:
                st.success("Correct Answer! ✓")
                st.write(f"Your Answer: {selected_answer}")

            else:
                st.error("Incorrect Answer ✗")
                st.write(f"Your Answer: {selected_answer}")

            st.write(f"Correct Answer: {correct_answer}")

            explanation = question.get("explanation")
            if explanation:
                st.info(f"Explanation: {explanation}")

def render_quiz(student):
    st.title("📝 AI Quiz Generator")
    st.write("Generate personalized MCQs using AI and your study notes.")

    topic = st.text_input(
        "Enter Quiz Topic",
        placeholder="e.g. Python Programming",
    )

    use_notes = st.checkbox(
        "Generate questions from my uploaded PDF notes",
        value=True,
    )
    if st.button("Generate Quiz", type="primary"):
        if not topic.strip():
            st.warning("Please enter a quiz topic.")
        else:
            notes = ""

            if use_notes:
                pdf_pages = st.session_state.get("pdf_pages", [])
                if pdf_pages:
                    notes = "\n\n".join(
                        page.get("text", "")
                        for page in pdf_pages
                        if page.get("text")
                    )

            if notes and not is_topic_relevant(topic.strip(), notes):
                st.session_state["pending_quiz_topic"] = topic.strip()
                st.session_state["quiz_generation_pending"] = True
            else:
                st.session_state["quiz_generation_pending"] = False

                try:
                    with st.spinner("Generating your AI quiz..."):
                        questions = generate_quiz(topic.strip(), notes)

                    st.session_state.quiz_questions = questions
                    st.session_state.quiz_topic = topic.strip()
                    st.session_state.quiz_submitted = False
                    st.session_state.quiz_generation_id = (
                        st.session_state.get("quiz_generation_id", 0) + 1
                    )

                    st.success("Your AI quiz is ready!")

                    if use_notes and not notes:
                        st.info(
                            "No uploaded PDF notes were found. "
                            "Questions were generated using the AI model's knowledge."
                        )

                except QuizGenerationError as error:
                    st.error(str(error))

    if st.session_state.get("quiz_generation_pending", False):
        pending_topic = st.session_state["pending_quiz_topic"]

        st.warning(
            f"The uploaded PDF notes may not be relevant to '{pending_topic}'. "
            "Generating questions from unrelated notes may reduce their accuracy."
        )

        col1, col2 = st.columns(2)

        if col1.button("Continue without PDF notes", key="continue_without_notes"):
            try:
                with st.spinner("Generating your AI quiz..."):
                    questions = generate_quiz(pending_topic, notes="")

                st.session_state.quiz_questions = questions
                st.session_state.quiz_topic = pending_topic
                st.session_state.quiz_submitted = False
                st.session_state.quiz_generation_id = (
                    st.session_state.get("quiz_generation_id", 0) + 1
                )
                st.session_state["quiz_generation_pending"] = False

                st.success("Your AI quiz is ready!")

            except QuizGenerationError as error:
                st.error(str(error))

        if col2.button("Cancel", key="cancel_quiz_generation"):
            st.session_state["quiz_generation_pending"] = False
            st.info("Quiz generation cancelled.")

    if (
        st.session_state.get("quiz_generation_pending", False)
        or "quiz_questions" not in st.session_state
        ):
        return

    questions = st.session_state.quiz_questions
    generation_id = st.session_state.get("quiz_generation_id", 0)

    st.divider()
    st.subheader(f"Quiz: {st.session_state.quiz_topic}")
    st.caption(f"Total Questions: {len(questions)}")

    if st.session_state.get("quiz_submitted", False):
        st.info("You have already submitted this quiz. Generate a new quiz to try again.")

        render_quiz_review(
            questions,
            st.session_state.get("quiz_student_answers", {}),
        )
        return

    student_answers = {}

    for index, question in enumerate(questions):
        st.subheader(f"Q{index + 1}. {question['question']}")

        answer = st.radio(
            "Select your answer:",
            question["options"],
            key=f"quiz_answer_{generation_id}_{index}",
            index=None,
        )

        if answer is not None:
            student_answers[index] = answer

    if st.button("Submit Quiz", type="primary"):
        results = evaluate_and_save_quiz(
            questions,
            student_answers,
            student["id"],
            st.session_state.quiz_topic,
        )

        st.session_state.quiz_submitted = True
        st.session_state["quiz_student_answers"] = student_answers

        st.success("Quiz submitted successfully!")

        col1, col2 = st.columns(2)

        col1.metric(
            "Score",
            f"{results['correct']} / {results['total']}",
        )

        col2.metric(
            "Percentage",
            f"{results['percentage']}%",
        )

        st.write(f"Correct: {results['correct']}")
        st.write(f"Incorrect: {results['incorrect']}")
        st.write(f"Unanswered: {results['unanswered']}")

        st.info("Your quiz attempt has been recorded.")

        render_quiz_review(
            questions,
            st.session_state.get("quiz_student_answers", {}),
        )


# --- Performance Analytics ------------------------------------------------------------
def render_analytics(student):
    st.title("📊 Performance Analytics")
    st.write(f"Your progress, {student['name']}!")

    dashboard = PerformanceDashboard()

    results = dashboard.get_student_performance(student["id"])

    if "message" in results:
        st.info(results["message"])
        return

    summary = dashboard.get_summary(student["id"])
    topic_data = dashboard.get_topic_dataframe(student["id"])

    # Performance summary
    col1, col2, col3 = st.columns(3)

    col1.metric("Topics Attempted", summary["topics_attempted"])
    col2.metric("Overall Average", f"{summary['overall_average']}%")
    col3.metric("Strong Topics", len(summary["strong_topics"]))

    st.divider()

    # ML-based score predictions
    st.subheader("🤖 AI-Based Score Predictions")

    predicted_scores = results.get("predicted_scores", {})

    if predicted_scores:
        prediction_columns = st.columns(len(predicted_scores))

        for column, (topic, score) in zip(
            prediction_columns,
            predicted_scores.items()
        ):
            column.metric(
                f"{topic} - Predicted Next Score",
                f"{score}%"
            )

        st.caption(
            "Predictions are estimates generated using your "
            "previous quiz performance."
        )
    else:
        st.info(
            "Score predictions are currently unavailable. "
            "Your performance analytics are still available."
        )

    st.divider()

    # Topic-wise performance chart
    st.subheader("📊 Topic-wise Performance")

    if not topic_data.empty:
        figure = px.bar(
            topic_data,
            x="topic",
            y="average_score",
            color="performance",
            text="average_score",
            range_y=[0, 100],
            labels={
                "topic": "Topic",
                "average_score": "Average Score (%)",
                "performance": "Performance Level"
            },
        )

        st.plotly_chart(figure, use_container_width=True)

        st.subheader("📋 Topic Performance Details")
        st.dataframe(topic_data, use_container_width=True)

    # Weak topics
    st.subheader("⚠️ Topics Needing Improvement")

    if summary["weak_topics"]:
        for topic in summary["weak_topics"]:
            st.warning(
                f"{topic}: "
                f"{summary['recommendations'][topic]}"
            )
    else:
        st.success("No weak topics identified!")

    # Strong topics
    st.subheader("⭐ Strong Topics")

    if summary["strong_topics"]:
        st.write(", ".join(summary["strong_topics"]))
    else:
        st.info("Keep practising to build strong topics!")
# --- Registry (Open/Closed: add a page here, nowhere else) ------------------------------

PAGE_REGISTRY = {
    "Dashboard": render_dashboard,
    "My Profile": render_profile,
    "AI Tutor": render_ai_tutor,
    "Study Materials": render_study_materials,
    "Quiz Generator": render_quiz,
    "Performance Analytics": render_analytics,
    "Study Planner": render_study_planner,
}
