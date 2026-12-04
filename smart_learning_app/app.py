
import streamlit as st
import database

# Create database tables
database.create_tables()

# Page configuration
st.set_page_config(
    page_title="Learnova AI | Smart Learning",
    page_icon="🎓",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #f5f3ff, #eef2ff);
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #171633, #29245a);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #29245a;
}

.subtitle {
    color: #77738f;
    font-size: 15px;
}

.metric-card {
    background: white;
    padding: 22px;
    border-radius: 18px;
    box-shadow: 0 5px 20px rgba(40,30,90,.08);
    border: 1px solid #e8e3ff;
}

.metric-label {
    color: #77738f;
    font-size: 14px;
}

.metric-value {
    color: #29245a;
    font-size: 28px;
    font-weight: 800;
}

.section-card {
    background: white;
    padding: 22px;
    border-radius: 18px;
    border: 1px solid #e8e3ff;
    margin-bottom: 15px;
}

div.stButton > button {
    background: linear-gradient(135deg,#8055e8,#5634b8);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 9px 20px;
}
</style>
""", unsafe_allow_html=True)

# Sidebar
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
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Personalized Learning Experience")

# Dashboard
if menu == "Dashboard":

    st.markdown(
        '<div class="main-title">Welcome to Learnova AI 👋</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="subtitle">Your personalized smart learning dashboard</div>',
        unsafe_allow_html=True
    )

    st.write("")

    students = database.get_students()
    plans = []
    results = []

    if students:
        selected_student = students[0]
        plans = database.get_study_plans(selected_student["id"])
        results = database.get_quiz_results(selected_student["id"])

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">👨‍🎓 Total Students</div><div class="metric-value">{len(students)}</div></div>',
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">📚 Study Plans</div><div class="metric-value">{len(plans)}</div></div>',
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">📝 Quiz Attempts</div><div class="metric-value">{len(results)}</div></div>',
            unsafe_allow_html=True
        )

    st.write("")
    st.subheader("✨ Learning Overview")

    left, right = st.columns(2)

    with left:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("### 📖 Your Learning Journey")
        st.write("Organize your subjects, manage study plans and track your progress.")
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("### 🎯 Your Goals")
        st.write("Stay consistent and achieve your academic goals with Learnova AI.")
        st.markdown('</div>', unsafe_allow_html=True)

# My Profile
elif menu == "My Profile":

    st.title("👤 My Student Profile")
    st.write("Enter your personal and academic details.")

    with st.form("profile_form"):
        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        age = st.number_input("Age", min_value=10, max_value=100, value=18)
        course = st.text_input("Course / Department")

        submitted = st.form_submit_button("Save Profile")

        if submitted:
            if name.strip() and email.strip():
                success = database.add_student(
                    name.strip(),
                    email.strip(),
                    int(age),
                    course.strip()
                )

                if success:
                    st.success("Student profile saved successfully!")
                else:
                    st.error("This email is already registered.")
            else:
                st.warning("Please enter your name and email.")

    st.subheader("Registered Students")
    students = database.get_students()

    if students:
        st.dataframe(
            [dict(student) for student in students],
            use_container_width=True
        )
    else:
        st.info("No student profiles added yet.")

# AI Tutor
elif menu == "AI Tutor":
    st.title("🤖 AI Tutor")
    st.info("AI Tutor module will be developed by Member 2.")

# Study Materials
elif menu == "Study Materials":
    st.title("📚 Study Materials")
    st.info("Study Materials module will be integrated in the next stage.")

# Quiz Generator
elif menu == "Quiz Generator":
    st.title("📝 Quiz Generator")
    st.info("Quiz Generator module will be developed by Member 2.")

# Performance Analytics
elif menu == "Performance Analytics":
    st.title("📊 Performance Analytics")
    students = database.get_students()

    if students:
        student = students[0]
        results = database.get_quiz_results(student["id"])

        if results:
            st.subheader("Your Quiz Results")

            for result in results:
                st.write(f"Subject: {result['subject']}")
                st.write(f"Score: {result['score']}%")
                st.progress(
                    min(max(float(result['score']) / 100, 0), 1)
                )
                st.divider()
        else:
            st.info("No quiz results available yet.")
    else:
        st.info("Add a student profile to view analytics.")
        
# Study Planner
elif menu == "Study Planner":
    st.title("📅 Study Planner")

    students = database.get_students()

    if not students:
        st.warning("Please create a student profile first.")
    else:
        student = students[0]

        with st.form("study_plan_form"):
            subject = st.text_input("Subject")
            task = st.text_input("Study Task")
            study_date = st.date_input("Study Date")

            submitted = st.form_submit_button("Add Study Plan")

            if submitted:
                if subject.strip() and task.strip():
                    database.add_study_plan(
                        student["id"],
                        subject.strip(),
                        task.strip(),
                        str(study_date)
                    )
                    st.success("Study plan added successfully!")
                    st.rerun()
                else:
                    st.warning("Please enter subject and task.")

        st.subheader("Your Study Plans")

        plans = database.get_study_plans(student["id"])

        if plans:
            st.dataframe(
                [dict(plan) for plan in plans],
                use_container_width=True
            )
        else:
            st.info("No study plans added yet.")
