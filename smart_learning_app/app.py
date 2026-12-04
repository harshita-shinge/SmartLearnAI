"""
Learnova AI — Streamlit entry point.

Now a thin shell: CSS lives in styles.py, pages live in pages.py,
and auth lives in auth.py. This file only handles session state,
navigation, and dispatch.
"""

from __future__ import annotations

import streamlit as st

from smart_learning_app import auth, database
from smart_learning_app.pages import PAGE_REGISTRY
from smart_learning_app.styles import BASE_CSS, MENU_ITEMS

# --- App bootstrap ------------------------------------------------------------
st.set_page_config(
    page_title="Learnova AI",
    page_icon="🎓",
    layout="wide",
)

st.markdown(BASE_CSS, unsafe_allow_html=True)

database.create_tables()

if "logged_in_student" not in st.session_state:
    st.session_state.logged_in_student = None


# --- Unauthenticated: show auth screens ---------------------------------------
if st.session_state.logged_in_student is None:

    st.title("🎓 Welcome to Learnova AI")
    st.write("Your Personalized Smart Learning Companion")

    auth.render_auth_screens()

    st.stop()


# --- Authenticated: sidebar + page dispatch -------------------------------------
student = st.session_state.logged_in_student

st.sidebar.markdown("# 🎓 Learnova AI")
st.sidebar.caption("Your Smart Learning Companion")

menu = st.sidebar.radio(
    "NAVIGATION",
    MENU_ITEMS,
    key="main_navigation",
)

st.sidebar.markdown("---")
st.sidebar.caption("Personalized Learning Experience")

if st.sidebar.button("🚪 Logout", key="logout_button"):
    st.session_state.logged_in_student = None
    st.rerun()

st.success("LOGIN SUCCESS - DASHBOARD LOADED")

PAGE_REGISTRY[menu](student)
