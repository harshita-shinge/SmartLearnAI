"""
Presentation-only CSS for Learnova AI.

Single Responsibility: the app's look and feel lives here, not
inside routing logic, so restyling never risks breaking behavior.
"""

BASE_CSS = """
<style>

/* Main application */
.stApp {
    background: linear-gradient(135deg, #080b18, #0d1224);
    color: #f4f4ff;
}

/* Main content */
[data-testid="stAppViewContainer"] {
    background: transparent;
}

[data-testid="stHeader"] {
    background: transparent;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0d1224;
    border-right: 1px solid rgba(174, 170, 255, 0.13);
}

[data-testid="stSidebar"] * {
    color: #f4f4ff;
}

/* Headings and text */
h1, h2, h3, h4, p, label, span {
    color: #f4f4ff;
}

.stMarkdown p {
    color: #c3c8dc;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: #11182c;
    border: 1px solid rgba(174, 170, 255, 0.13);
    padding: 18px;
    border-radius: 16px;
}

[data-testid="stMetricLabel"] {
    color: #858da9 !important;
}

[data-testid="stMetricValue"] {
    color: #b49cff !important;
}

/* Input fields */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea {
    background-color: #151e35 !important;
    color: #f4f4ff !important;
    border: 1px solid rgba(174, 170, 255, 0.2) !important;
    border-radius: 10px;
}

/* Buttons */
.stButton button,
.stFormSubmitButton button {
    background: linear-gradient(135deg, #9475ff, #704cf5);
    color: white !important;
    border: none;
    border-radius: 10px;
    padding: 8px 18px;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    border: 1px solid #50d9ef;
    color: white !important;
}

/* Forms */
[data-testid="stForm"] {
    background: #11182c;
    padding: 25px;
    border-radius: 16px;
    border: 1px solid rgba(174, 170, 255, 0.13);
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid rgba(174, 170, 255, 0.13);
    border-radius: 12px;
}

/* Dividers */
hr {
    border-color: rgba(174, 170, 255, 0.13);
}

/* Links */
a {
    color: #50d9ef !important;
}


/* Notifications */
[data-testid="stAlert"] {
    background: #11182c !important;
    border: 1px solid rgba(174, 170, 255, 0.2) !important;
    border-radius: 12px;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: #c3c8dc !important;
}

[data-testid="stAlert"] svg {
    fill: #50d9ef !important;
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
