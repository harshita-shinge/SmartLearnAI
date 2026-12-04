"""
Presentation-only CSS for Learnova AI.

Single Responsibility: the app's look and feel lives here, not
inside routing logic, so restyling never risks breaking behavior.
"""

BASE_CSS = """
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
"""

MENU_ITEMS = [
    "Dashboard",
    "My Profile",
    "AI Tutor",
    "Study Materials",
    "Quiz Generator",
    "Performance Analytics",
    "Study Planner",
]
