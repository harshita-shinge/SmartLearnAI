"""
Authentication UI for Learnova AI.

Single Responsibility: the Login / Sign Up screens only.
Validation rules match the original signup flow exactly.
"""

from __future__ import annotations

import streamlit as st

from smart_learning_app import database

MIN_PASSWORD_LENGTH = 8


def _render_signup() -> None:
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

    if not submitted:
        return

    if not name.strip() or not email.strip():
        st.error("Please enter your name and email.")
        return

    if len(password) < MIN_PASSWORD_LENGTH:
        st.error("Password must contain at least 8 characters.")
        return

    if password != confirm_password:
        st.error("Passwords do not match.")
        return

    success = database.register_student(
        name.strip(),
        email.strip(),
        password,
        int(age),
        course.strip(),
    )

    if success:
        st.success("Account created! Please Login.")
    else:
        st.error("This email is already registered.")


def _render_login() -> None:
    st.subheader("Login to Your Account")

    with st.form("login_form"):
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")

    if not submitted:
        return

    student = database.authenticate_student(email, password)

    if student:
        st.session_state.logged_in_student = dict(student)
        st.rerun()
    else:
        st.error("Invalid email or password.")


def render_auth_screens() -> None:
    """Render the Login / Sign Up radio + chosen screen."""
    auth_choice = st.radio(
        "Choose an option",
        ["Login", "Sign Up"],
        horizontal=True,
    )

    if auth_choice == "Sign Up":
        _render_signup()
    else:
        _render_login()
