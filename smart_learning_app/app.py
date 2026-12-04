from modules.quiz import evaluate_and_save_quiz
import streamlit as st
from smart_learning_app import database

st.set_page_config(
    page_title="Learnova AI",
    page_icon="🎓",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #f4efff, #eef6ff);
    color: #24213b;
}
h1, h2, h3, p, label {
    color: #24213b !important;
}
.stTextInput input, .stNumberInput input {
    background-color: white !important;
    color: #24213b !important;
}
.stButton button, .stFormSubmitButton button {
    background-color: #6842c2 !important;
    color: white !important;
    border-radius: 10px;
    border: none;
}
[data-testid="stForm"] {
    background: white;
    padding: 25px;
    border-radius: 16px;
    border: 1px solid #e5def5;
}
</style>
""", unsafe_allow_html=True)

database.create_tables()

if "logged_in_student" not in st.session_state:
    st.session_state.logged_in_student = None

# LOGIN AND SIGNUP
if st.session_state.logged_in_student is None:

    st.title("🎓 Welcome to Learnova AI")
    st.write("Your Personalized Smart Learning Companion")

    auth_choice = st.radio(
        "Choose an option",
        ["Login", "Sign Up"],
        horizontal=True
    )

    if auth_choice == "Sign Up":
        st.subheader("Create Your Account")

        with st.form("signup_form"):
            name = st.text_input("Full Name")
            email = st.text_input("Email Address")
            age = st.number_input(
                "Age", min_value=10, max_value=100, value=18
            )
            course = st.text_input("Course / Department")
            password = st.text_input("Password", type="password")
            confirm_password = st.text_input(
                "Confirm Password", type="password"
            )

            submitted = st.form_submit_button("Create Account")

            if submitted:
                if not name.strip() or not email.strip():
                    st.error("Please enter your name and email.")
                elif len(password) < 8:
                    st.error("Password must contain at least 8 characters.")
                elif password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    success = database.register_student(
                        name.strip(),
                        email.strip(),
                        password,
                        int(age),
                        course.strip()
                    )

                    if success:
                        st.success("Account created! Please Login.")
                    else:
                        st.error("This email is already registered.")

    else:
        st.subheader("Login to Your Account")

        with st.form("login_form"):
            email = st.text_input("Email Address")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login")

            if submitted:
                student = database.authenticate_student(email, password)

                if student:
                    st.session_state.logged_in_student = dict(student)
                    st.rerun()
                else:
                    st.error("Invalid email or password.")

    st.stop()

# SIDEBAR
st.sidebar.markdown("# 🎓 Learnova AI")
st.sidebar.caption("Your Smart Learning Companion")

menu = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "My Profile",
        "AI Tutor",
        "Study Materials",
        "Quiz Generator",
        "Performance Analytics",
        "Study Planner"
    ],
    key="main_navigation"
)

st.sidebar.markdown("---")
st.sidebar.caption("Personalized Learning Experience")

if st.sidebar.button("🚪 Logout", key="logout_button"):
    st.session_state.logged_in_student = None
    st.rerun()

student = st.session_state.logged_in_student
st.success("LOGIN SUCCESS - DASHBOARD LOADED")
# DASHBOARD
if menu == "Dashboard":

    st.title("🎓 Student Dashboard")
    st.subheader(f"Welcome back, {student['name']}!")
    st.write("Your Personalized Smart Learning Companion")

    st.info("Explore your learning tools using the sidebar.")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Student Account", "Active")

    with col2:
        st.metric("Learning Platform", "Learnova AI")

# MY PROFILE
elif menu == "My Profile":

    st.title("👤 My Student Profile")
    st.write("Update your personal and academic information.")

    with st.form("profile_form"):

        st.subheader("Personal Information")

        name = st.text_input(
            "Full Name",
            value=student.get("name") or ""
        )

        email = st.text_input(
            "Email Address",
            value=student.get("email") or "",
            disabled=True
        )

        mobile = st.text_input(
            "Mobile Number",
            value=student.get("mobile_number") or ""
        )

        age = st.text_input(
            "Age",
            value=str(student.get("age") or "")
        )

        dob = st.text_input(
            "Date of Birth (DD-MM-YYYY)",
            value=student.get("date_of_birth") or ""
        )

        st.subheader("Academic Information")

        class_year = st.text_input(
            "Class / Year",
            value=student.get("class_year") or ""
        )

        stream = st.text_input(
            "Stream",
            value=student.get("stream") or ""
        )

        course = st.text_input(
            "Course / Branch",
            value=student.get("course") or ""
        )

        institution = st.text_input(
            "College / School Name",
            value=student.get("institution") or ""
        )

        roll_number = st.text_input(
            "Roll Number",
            value=student.get("roll_number") or ""
        )

        submitted = st.form_submit_button("Save Profile")

        if submitted:
            if not name.strip():
                st.error("Please enter your full name.")

            elif age.strip() and not age.strip().isdigit():
                st.error("Please enter a valid age.")

            else:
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
                    dob.strip()
                )

                if updated_student:
                    st.session_state.logged_in_student = updated_student
                    st.success("Profile updated successfully!")
                else:
                    st.error("Unable to update profile.")

# AI TUTOR
elif menu == "AI Tutor":

    st.title("🤖 AI Tutor")
    st.write("Your personal AI learning assistant.")
    st.info("AI Tutor functionality will be connected here.")

# STUDY MATERIALS
elif menu == "Study Materials":

    st.title("📚 Study Materials")
    st.write("Access and manage your study materials.")
    st.info("Study Materials functionality will be connected here.")


# QUIZ GENERATOR
elif menu == "Quiz Generator":

    st.title("📝 Quiz Generator")

    topic = st.text_input("Enter Quiz Topic")

    questions = [
        {
            "question": "What does AI stand for?",
            "options": ["Artificial Intelligence", "Automatic Internet", "Advanced Input", "None"],
            "correct_answer": "Artificial Intelligence"
        },
        {
            "question": "Which language is commonly used in AI?",
            "options": ["HTML", "Python", "CSS", "SQL"],
            "correct_answer": "Python"
        },
        {
            "question": "What is Machine Learning?",
            "options": [
                "A programming language",
                "A type of database",
                "A subset of AI",
                "An operating system"
            ],
            "correct_answer": "A subset of AI"
        }
    ]

    if st.button("Generate Quiz"):
        st.session_state.quiz_questions = questions
        st.session_state.quiz_topic = topic if topic else "General Knowledge"
        st.session_state.quiz_submitted = False

    if "quiz_questions" in st.session_state:

        student_answers = {}

        for index, question in enumerate(st.session_state.quiz_questions):

            st.subheader(f"Q{index + 1}. {question['question']}")

            answer = st.radio(
                "Select your answer:",
                question["options"],
                key=f"quiz_answer_{index}"
            )

            student_answers[index] = answer

        if st.button("Submit Quiz"):

            results = evaluate_and_save_quiz(
                st.session_state.quiz_questions,
                student_answers,
                student["id"],
                st.session_state.quiz_topic
            )

            st.session_state.quiz_submitted = True

            st.success("Quiz submitted successfully!")

            st.metric("Score", f"{results['correct']} / {results['total']}")
            st.metric("Percentage", f"{results['percentage']}%")
            st.write(f"Correct: {results['correct']}")
            st.write(f"Incorrect: {results['incorrect']}")
            st.write(f"Unanswered: {results['unanswered']}")

# PERFORMANCE ANALYTICS
elif menu == "Performance Analytics":

    st.title("📊 Performance Analytics")
    st.write(f"Your progress, {student['name']}!")

    results = database.get_quiz_results(student["id"])

    if results:
        total_quizzes = len(results)
        average_score = sum(
            float(result["score"]) for result in results
        ) / total_quizzes

        col1, col2 = st.columns(2)

        col1.metric("Total Quizzes", total_quizzes)
        col2.metric("Average Score", f"{average_score:.2f}%")

    else:
        st.info("No quiz results available yet.")

# STUDY PLANNER
elif menu == "Study Planner":

    st.title("📅 Study Planner")
    st.write("Organize your daily study tasks.")
    st.info("Study Planner functionality will be connected here.")
