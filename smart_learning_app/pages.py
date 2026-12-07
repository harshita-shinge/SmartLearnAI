"""
Page renderers for Learnova AI.

Each page is a self-contained function taking the logged-in student,
so adding a page means writing one function and registering it —
no more elif chain in the router (Open/Closed).
"""


from __future__ import annotations

from modules.performance import PerformanceDashboard

import streamlit as st
import streamlit.components.v1 as components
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
from textwrap import dedent
import re
import hashlib

import html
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
    """Student dashboard — layout/presentation only.

    All metrics are real: PerformanceDashboard.get_summary() and
    database.get_quiz_attempts() are the single sources of truth.
    """

    def _navigate_to(page):
        st.session_state["main_navigation"] = page

    # Page-scoped styling (does not touch styles.py)
    st.markdown(
        """
        <style>
        .lnv-hero {
            background: linear-gradient(135deg, #1a1147 0%, #241b5e 55%, #31207d 100%);
            border: 1px solid rgba(180, 156, 255, 0.22);
            border-radius: 20px;
            padding: 28px 32px;
            margin-bottom: 22px;
        }
        .lnv-hero h1 {
            margin: 0;
            font-size: 1.75rem;
            color: #ffffff;
        }
        .lnv-hero p {
            margin: 6px 0 0 0;
            color: #c3c8dc;
            font-size: 1rem;
        }
        .lnv-hero .lnv-greeting {
            color: #b49cff;
            font-weight: 600;
            letter-spacing: 0.4px;
            text-transform: uppercase;
            font-size: 0.8rem;
        }
        .lnv-stat-card {
            background: linear-gradient(160deg, #131a31 0%, #182142 100%);
            border: 1px solid rgba(180, 156, 255, 0.16);
            border-radius: 16px;
            padding: 18px 20px;
            height: 100%;
            transition: transform 0.18s ease, border-color 0.18s ease;
        }
        .lnv-stat-card:hover {
            transform: translateY(-3px);
            border-color: rgba(180, 156, 255, 0.42);
        }
        .lnv-stat-icon {
            width: 38px; height: 38px;
            border-radius: 10px;
            display: flex; align-items: center; justify-content: center;
            font-size: 19px;
            margin-bottom: 10px;
            background: rgba(148, 117, 255, 0.16);
        }
        .lnv-stat-value {
            font-size: 1.7rem;
            font-weight: 700;
            color: #b49cff;
            line-height: 1.15;
        }
        .lnv-stat-label {
            font-size: 0.82rem;
            color: #8f97b3;
            margin-top: 4px;
        }
        .lnv-stat-sub {
            font-size: 0.74rem;
            color: #6d7590;
            margin-top: 6px;
        }
        .lnv-section-title {
            font-size: 1.08rem;
            font-weight: 700;
            color: #f4f4ff;
            margin: 26px 0 4px 0;
        }
        .lnv-section-caption {
            font-size: 0.85rem;
            color: #8f97b3;
            margin-bottom: 12px;
        }
        .lnv-activity-card {
            background: #131a31;
            border: 1px solid rgba(180, 156, 255, 0.14);
            border-radius: 14px;
            padding: 14px 18px;
            display: flex;
            align-items: center;
            gap: 16px;
        }
        .lnv-activity-score {
            min-width: 62px;
            text-align: center;
            font-weight: 700;
            font-size: 0.95rem;
            border-radius: 10px;
            padding: 8px 6px;
        }
        .lnv-score-good { background: rgba(52, 199, 123, 0.14); color: #4ade80; }
        .lnv-score-mid { background: rgba(245, 180, 66, 0.14); color: #fbbf24; }
        .lnv-score-bad { background: rgba(248, 91, 91, 0.14); color: #f87171; }
        .lnv-activity-topic {
            font-weight: 600;
            color: #f4f4ff;
        }
        .lnv-activity-meta {
            font-size: 0.78rem;
            color: #8f97b3;
        }
        .lnv-action-card {
            background: linear-gradient(160deg, #131a31 0%, #1a1f3d 100%);
            border: 1px solid rgba(180, 156, 255, 0.16);
            border-radius: 16px;
            padding: 20px;
            height: 100%;
            transition: transform 0.18s ease, border-color 0.18s ease;
        }
        .lnv-action-card:hover {
            transform: translateY(-3px);
            border-color: rgba(148, 117, 255, 0.5);
        }
        .lnv-action-icon {
            font-size: 26px;
            margin-bottom: 8px;
        }
        .lnv-action-title {
            font-weight: 700;
            color: #f4f4ff;
            font-size: 1rem;
        }
        .lnv-action-desc {
            font-size: 0.82rem;
            color: #8f97b3;
            margin-top: 6px;
            line-height: 1.45;
        }
        .lnv-empty {
            background: #131a31;
            border: 1px dashed rgba(180, 156, 255, 0.3);
            border-radius: 16px;
            padding: 32px 24px;
            text-align: center;
        }
        .lnv-empty .lnv-empty-icon { font-size: 34px; margin-bottom: 8px; }
        .lnv-empty .lnv-empty-title {
            font-weight: 700; color: #f4f4ff; font-size: 1.05rem;
        }
        .lnv-empty .lnv-empty-desc {
            font-size: 0.86rem; color: #8f97b3; margin-top: 6px;
        }
        @media (max-width: 768px) {
            .lnv-hero { padding: 20px; }
            .lnv-hero h1 { font-size: 1.35rem; }
        }

        .lnv-hero-accent {
            display: inline-block;
            width: 40px;
            height: 4px;
            background: linear-gradient(90deg, #b49cff, #9475ff);
            border-radius: 2px;
            margin-bottom: 12px;
        }
        .lnv-hero-subtitle {
            font-size: 0.88rem;
            color: #94a3b8;
            margin-top: 8px;
            line-height: 1.5;
        }
        .lnv-stat-accent {
            position: absolute;
            top: 0; left: 0; right: 0;
            height: 4px;
            border-radius: 16px 16px 0 0;
        }
        .lnv-stat-accent-good { background: linear-gradient(90deg, #4ade80, #22c55e); }
        .lnv-stat-accent-mid { background: linear-gradient(90deg, #fbbf24, #d97706); }
        .lnv-stat-accent-bad { background: linear-gradient(90deg, #fb7185, #ef4444); }
        .lnv-stat-accent-neutral { background: linear-gradient(90deg, #9475ff, #7c3aed); }
        .lnv-activity-rank {
            width: 32px; height: 32px;
            border-radius: 8px;
            display: flex; align-items: center; justify-content: center;
            font-weight: 700; font-size: 0.85rem;
            color: #ffffff;
            background: rgba(148, 117, 255, 0.16);
            flex-shrink: 0;
        }
        .lnv-activity-rank-1 { background: rgba(251, 191, 36, 0.20); color: #fbbf24; }
        .lnv-activity-rank-2 { background: rgba(148, 117, 255, 0.20); color: #b49cff; }
        .lnv-activity-rank-3 { background: rgba(74, 222, 128, 0.20); color: #4ade80; }
        .lnv-activity-rank-other { background: rgba(146, 163, 184, 0.16); color: #94a3b8; }
        .lnv-radar-card {
            background: var(--lnv-bg-2);
            border: 1px solid var(--lnv-border);
            border-radius: var(--lnv-radius-lg);
            padding: 20px;
            box-shadow: var(--lnv-shadow-sm);
        }
        .lnv-continue-card {
            position: relative;
            overflow: hidden;
        }
        .lnv-continue-card::before {
            content: "";
            position: absolute;
            top: 0; left: 0; width: 100%; height: 3px;
            background: linear-gradient(90deg, #9475ff, #b49cff);
            border-radius: 16px 16px 0 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # --- Hero welcome banner -----------------------------------------------
    st.markdown(
        f"""
        <div class="lnv-hero">
            <div class="lnv-hero-accent"></div>
            <div class="lnv-greeting">🎓 Learnova AI · Student Dashboard</div>
            <h1>Welcome back, {html.escape(str(student['name']))}! 👋</h1>
            <p>Your personalized AI learning companion — track progress,
            master topics, and stay ahead of your goals.</p>
            <div class="lnv-hero-subtitle">
                Continue where you left off or explore something new today.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- Real data (unchanged sources) --------------------------------------
    dashboard = PerformanceDashboard()
    summary = dashboard.get_summary(student["id"])
    attempts = database.get_quiz_attempts(student["id"])

    # Summary metrics (same fallback logic as before)
    if "message" in summary:
        overall_average = 0
        strong_topics = 0
        weak_topics = 0
        strong_topic_names = []
    else:
        overall_average = summary["overall_average"]
        strong_topics = len(summary["strong_topics"])
        weak_topics = len(summary["weak_topics"])
        strong_topic_names = summary["strong_topics"]

    # --- Learning overview stat cards ---------------------------------------
    st.markdown('<div class="lnv-section-title">Your Learning Overview</div>', unsafe_allow_html=True)
    st.markdown('<div class="lnv-section-caption">Real-time summary of your quiz performance</div>', unsafe_allow_html=True)

    def _score_tone(percentage):
        if percentage >= 75:
            return "lnv-score-good"
        if percentage >= 50:
            return "lnv-score-mid"
        return "lnv-score-bad"

    def _stat_accent(percentage):
        if percentage >= 75:
            return "lnv-stat-accent-good"
        if percentage >= 50:
            return "lnv-stat-accent-mid"
        if percentage > 0:
            return "lnv-stat-accent-bad"
        return "lnv-stat-accent-neutral"

    stat_cards = [
        {
            "icon": "🎯",
            "value": f"{overall_average}%",
            "label": "Overall Average",
            "sub": (
                "Keep going!"
                if overall_average >= 75
                else ("Getting there — keep practising" if overall_average > 0 else "No attempts yet")
            ),
            "accent": _stat_accent(overall_average),
        },
        {
            "icon": "📝",
            "value": str(len(attempts)),
            "label": "Quizzes Completed",
            "sub": "Across all topics" if attempts else "Start with your first quiz",
            "accent": "lnv-stat-accent-neutral",
        },
        {
            "icon": "⭐",
            "value": str(strong_topics),
            "label": "Strong Topics",
            "sub": (
                ", ".join(
                    html.escape(str(topic))
                    for topic in strong_topic_names[:3]
                )
                if strong_topic_names
                else "Build your first strong topic"
            ),
            "accent": "lnv-stat-accent-good" if strong_topics else "lnv-stat-accent-neutral",
        },
        {
            "icon": "📈",
            "value": str(weak_topics),
            "label": "Topics to Improve",
            "sub": (
                "Revise these next"
                if weak_topics
                else "Nothing needs revision right now"
            ),
            "accent": "lnv-stat-accent-bad" if weak_topics else "lnv-stat-accent-neutral",
        },
    ]

    stat_cols = st.columns(4)
    for col, card in zip(stat_cols, stat_cards):
        with col.container():
            st.markdown(
                f"""
                <div class="lnv-stat-card" style="position: relative;">
                    <div class="lnv-stat-accent {card['accent']}"></div>
                    <div class="lnv-stat-icon">{card['icon']}</div>
                    <div class="lnv-stat-value">{card['value']}</div>
                    <div class="lnv-stat-label">{card['label']}</div>
                    <div class="lnv-stat-sub">{card['sub']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # --- Recent quiz activity -----------------------------------------------
    st.markdown('<div class="lnv-section-title">⏱️ Recent Quiz Activity</div>', unsafe_allow_html=True)
    st.markdown('<div class="lnv-section-caption">Your five most recent attempts</div>', unsafe_allow_html=True)

    if not attempts:
        st.markdown(
            """
            <div class="lnv-empty">
                <div class="lnv-empty-icon">🧭</div>
                <div class="lnv-empty-title">No quiz activity yet</div>
                <div class="lnv-empty-desc">Generate your first quiz from the
                Quiz Generator page to start tracking your progress here.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        for index, attempt in enumerate(attempts[:5]):
            tone = _score_tone(float(attempt["percentage"]))
            rank_class = (
                "lnv-activity-rank-1" if index == 0
                else "lnv-activity-rank-2" if index == 1
                else "lnv-activity-rank-3" if index == 2
                else "lnv-activity-rank-other"
            )
            rank_label = str(index + 1)
            st.markdown(
                f"""
                <div class="lnv-activity-card">
                    <div class="lnv-activity-rank {rank_class}">{rank_label}</div>
                    <div class="lnv-activity-score {tone}">
                        {float(attempt['percentage']):.0f}%
                    </div>
                    <div style="flex: 1;">
                        <div class="lnv-activity-topic">{html.escape(str(attempt['topic']))}</div>
                        <div class="lnv-activity-meta">
                            {html.escape(str(attempt['attempted_at']))} &nbsp;·&nbsp;
                            Score {attempt['score']:.0f}/{attempt['total_questions']}
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # --- Score progression (dark-themed Plotly) --------------------------
        st.markdown('<div class="lnv-section-title">📈 Your Score Progression</div>', unsafe_allow_html=True)
        st.markdown('<div class="lnv-section-caption">Percentage scored on every attempt, in chronological order</div>', unsafe_allow_html=True)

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

        figure.update_traces(
            line=dict(width=3, shape="spline"),
            marker=dict(size=9, color="#b49cff", line=dict(width=2, color="#704cf5")),
            hovertemplate="Attempt %{x}<br>%{y:.1f}%<br>Topic: %{customdata[0]}<extra></extra>",
        )

        figure.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="#11182c",
            font_color="#c3c8dc",
            height=340,
            margin=dict(l=30, r=30, t=30, b=30),
            yaxis=dict(
                gridcolor="rgba(180,156,255,0.12)",
                zerolinecolor="rgba(180,156,255,0.25)",
            ),
            xaxis=dict(
                gridcolor="rgba(180,156,255,0.08)",
                tickmode="linear",
                tick0=1,
                dtick=max(1, len(chart_data) // 10),
            ),
            hoverlabel=dict(
                bgcolor="#1a1f3d",
                bordercolor="#9475ff",
                font_color="#f4f4ff",
            ),
        )

        st.plotly_chart(figure, width="stretch")

        # --- Topic performance radar chart (only with sufficient data) -------
        topic_df = dashboard.get_topic_dataframe(student["id"])
        if not topic_df.empty and len(topic_df) >= 3:
            st.markdown('<div class="lnv-section-title">🎯 Topic Performance Radar</div>', unsafe_allow_html=True)
            st.markdown('<div class="lnv-section-caption">Your average score across topics</div>', unsafe_allow_html=True)

            radar_df = topic_df.copy()
            radar_df = radar_df.sort_values("average_score", ascending=False)

            figure_radar = px.line_polar(
                radar_df,
                r="average_score",
                theta="topic",
                color="performance",
                color_discrete_map={
                    "Strong": "#4ade80",
                    "Needs Revision": "#fbbf24",
                    "Weak": "#fb7185",
                },
                line_close=True,
                range_r=[0, 100],
                labels={
                    "average_score": "Avg Score (%)",
                    "topic": "Topic",
                    "performance": "Level",
                },
            )

            figure_radar.update_traces(
                fill="toself",
                line=dict(width=2),
                marker=dict(size=6, symbol="diamond"),
            )

            figure_radar.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="#11182c",
                font_color="#c3c8dc",
                height=400,
                margin=dict(l=40, r=40, t=40, b=40),
                polar=dict(
                    bgcolor="rgba(0,0,0,0)",
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100],
                        gridcolor="rgba(180,156,255,0.12)",
                        tickfont=dict(color="#94a3b8"),
                    ),
                    angularaxis=dict(
                        gridcolor="rgba(180,156,255,0.12)",
                        tickfont=dict(color="#c3c8dc", size=11),
                    ),
                ),
                legend=dict(
                    bgcolor="rgba(0,0,0,0)",
                    font_color="#c3c8dc",
                    orientation="h",
                    yanchor="bottom",
                    y=-0.2,
                    xanchor="center",
                    x=0.5,
                ),
                hoverlabel=dict(
                    bgcolor="#1a1f3d",
                    bordercolor="#9475ff",
                    font_color="#f4f4ff",
                ),
            )

            st.plotly_chart(figure_radar, width="stretch")

    # --- Quick actions -------------------------------------------------------
    st.markdown('<div class="lnv-section-title">🚀 Quick Actions</div>', unsafe_allow_html=True)
    st.markdown('<div class="lnv-section-caption">Jump straight back into learning</div>', unsafe_allow_html=True)

    quick_actions = [
        {
            "icon": "📝",
            "title": "Quiz Generator",
            "desc": "Create AI-generated MCQs on any topic, or from your uploaded PDF notes.",
            "page": "Quiz Generator",
        },
        {
            "icon": "🤖",
            "title": "AI Tutor",
            "desc": "Ask questions in English, Hindi or Marathi, and chat with your notes via RAG.",
            "page": "AI Tutor",
        },
        {
            "icon": "📚",
            "title": "Study Materials",
            "desc": "Upload PDF notes once — they become available for quizzes and the AI Tutor.",
            "page": "Study Materials",
        },
        {
            "icon": "📊",
            "title": "Performance Analytics",
            "desc": "Review topic-wise strengths, weak areas and ML-based score predictions.",
            "page": "Performance Analytics",
        },
    ]

    action_cols = st.columns(4)
    for col, action in zip(action_cols, quick_actions):
        with col.container():
            st.markdown(
                f"""
                <div class="lnv-action-card lnv-continue-card">
                    <div class="lnv-action-icon" style="background: rgba(148, 117, 255, 0.16); width: 44px; height: 44px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 20px; margin-bottom: 12px;">{action['icon']}</div>
                    <div class="lnv-action-title">{action['title']}</div>
                    <div class="lnv-action-desc">{action['desc']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            # Navigation button sits inside the same column so the whole
            # card area is clickable via the existing sidebar router.
            col.button(
                f"Open {action['page']}",
                key=f"dash_open_{action['page'].replace(' ', '_')}",
                on_click=_navigate_to,
                args=(action["page"],),
            )

    # --- Continue Learning ----------------------------------------------------
    st.markdown('<div class="lnv-section-title">💡 Continue Learning</div>', unsafe_allow_html=True)
    st.markdown('<div class="lnv-section-caption">Recommended next steps based on your activity</div>', unsafe_allow_html=True)

    if attempts:
        latest_topic = html.escape(str(attempts[0]["topic"]))
        continue_actions = [
            {
                "icon": "🔄",
                "title": f"Practise {latest_topic} again",
                "desc": "Re-attempt a quiz on your most recent topic to reinforce what you learned.",
                "page": "Quiz Generator",
            },
            {
                "icon": "🧠",
                "title": "Ask the AI Tutor",
                "desc": "Clear up any doubts about your recent topics with a conversational explanation.",
                "page": "AI Tutor",
            },
            {
                "icon": "🗓️",
                "title": "Plan your next session",
                "desc": "Add a study task and get priority recommendations for weak subjects.",
                "page": "Study Planner",
            },
        ]
    else:
        continue_actions = [
            {
                "icon": "📝",
                "title": "Take your first quiz",
                "desc": "Pick any topic and generate a 5-question quiz to get your baseline score.",
                "page": "Quiz Generator",
            },
            {
                "icon": "📚",
                "title": "Upload your study notes",
                "desc": "Upload a PDF so quizzes and the AI Tutor can work directly from your material.",
                "page": "Study Materials",
            },
            {
                "icon": "🤖",
                "title": "Meet your AI Tutor",
                "desc": "Try asking a question — no notes needed for general study help.",
                "page": "AI Tutor",
            },
        ]

    continue_cols = st.columns(3)
    for col, item in zip(continue_cols, continue_actions):
        with col.container():
            st.markdown(
                f"""
                <div class="lnv-action-card lnv-continue-card">
                    <div class="lnv-action-icon" style="background: rgba(148, 117, 255, 0.16); width: 44px; height: 44px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 20px; margin-bottom: 12px;">{item['icon']}</div>
                    <div class="lnv-action-title">{item['title']}</div>
                    <div class="lnv-action-desc">{item['desc']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            col.button(
                f"Go to {item['page']}",
                key=f"dash_go_{item['page'].replace(' ', '_')}",
                on_click=_navigate_to,
                args=(item["page"],),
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

    # --- Chat UI styling (message bubbles, suggestion chips) ---
    st.markdown(
        """
        <style>
        .lnv-chat-bubble-user {
            background: linear-gradient(135deg, #9b83f5, #8065e9);
            color: #ffffff;
            padding: 10px 16px;
            border-radius: 16px 16px 4px 16px;
            margin: 8px 0 8px auto;
            max-width: 80%;
            box-shadow: var(--lnv-shadow-glow);
        }
        .lnv-chat-bubble-ai {
            background: var(--lnv-bg-2);
            border: 1px solid var(--lnv-border);
            color: var(--lnv-text-body);
            padding: 10px 16px;
            border-radius: 16px 16px 16px 4px;
            margin: 8px auto 8px 0;
            max-width: 80%;
        }
        .lnv-suggestion-chip {
            background: var(--lnv-bg-2);
            border: 1px solid var(--lnv-border);
            color: var(--lnv-text-body);
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 0.85rem;
            cursor: pointer;
            transition: all 0.15s ease;
            margin: 4px;
            display: inline-block;
        }
        .lnv-suggestion-chip:hover {
            background: var(--lnv-accent);
            color: #ffffff;
            border-color: var(--lnv-accent);
            transform: translateY(-1px);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # --- Clear chat control (student-isolated) ---
    clear_key = prefix + "clear_confirm"
    if clear_key not in st.session_state:
        st.session_state[clear_key] = False

    col_clear, col_spacer = st.columns([1, 5])
    if col_clear.button("🗑️ Clear Chat", key=f"clear_chat_{student_id}"):
        st.session_state[clear_key] = True

    if st.session_state[clear_key]:
        st.warning("Clear this conversation? This cannot be undone.")
        col_yes, col_no, _ = st.columns([1, 1, 5])
        if col_yes.button("Yes, clear", key=f"clear_yes_{student_id}"):
            st.session_state[history_key] = []
            st.session_state[clear_key] = False
            st.rerun()
        if col_no.button("Cancel", key=f"clear_no_{student_id}"):
            st.session_state[clear_key] = False
            st.rerun()

    # --- Display previous conversation with styled bubbles ---
    st.subheader("💬 Chat with Learnova AI")

    if not st.session_state[history_key]:
        # Suggestion chips shown before the first message
        st.caption("Try asking:")
        suggestions = [
            "Explain a concept simply.",
            "Summarize my study topic.",
            "Give me an example.",
            "Help me prepare for exams.",
        ]
        chip_cols = st.columns(len(suggestions))
        for col, suggestion in zip(chip_cols, suggestions):
            if col.button(suggestion, key=f"chip_{student_id}_{suggestions.index(suggestion)}"):
                st.session_state[prefix + "pending_question"] = suggestion
                st.rerun()
    else:
        for message in st.session_state[history_key]:
            is_user = message["role"] == "user"
            avatar = "👤" if is_user else "🤖"
            avatar_class = "lnv-chat-avatar-user" if is_user else "lnv-chat-avatar-ai"
            bubble_class = "lnv-chat-bubble-user" if is_user else "lnv-chat-bubble-ai"
            st.markdown(
                f"""
                <div class="lnv-chat-message">
                    <div class="lnv-chat-avatar {avatar_class}">{avatar}</div>
                    <div class="{bubble_class}">{message['content']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # --- Accept a new question (chat input or suggestion chip) ---
    question = st.chat_input("Ask me anything...")

    pending_question = st.session_state.get(prefix + "pending_question")
    if pending_question:
        st.session_state.pop(prefix + "pending_question", None)
        question = pending_question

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
        # 🔥 STUDY STREAK
    streak = database.get_study_streak(student_id)

    st.markdown("### 🔥 Your Study Streak")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Current Streak",
            f"{streak['current_streak']} days 🔥"
        )

    with col2:
        st.metric(
            "Longest Streak",
            f"{streak['longest_streak']} days 🏆"
        )

    if streak["current_streak"] > 0:
        st.success("You're growing your learning habit! Keep it going! 🌱")
    else:
        st.info("Complete a study task today to start your first streak! 🌸")
    st.write("DEBUG STUDENT ID:", student_id)
    # 🌸 DREAMY KAWAII STUDY GARDEN
    garden = database.get_study_garden(student_id)

    if garden is None:
        st.error("Garden data is missing. Please check the database.")
        st.stop()

    xp = garden["xp"]
    completed = garden["total_tasks_completed"]

    if xp < 50:
        plant = "🌰"
        stage = "Tiny Seed"
        next_level = 50
        base_xp = 0
    elif xp < 100:
        plant = "🌱"
        stage = "Little Sprout"
        next_level = 100
        base_xp = 50
    elif xp < 200:
        plant = "🌿"
        stage = "Growing Plant"
        next_level = 200
        base_xp = 100
    else:
        plant = "🌸"
        stage = "Blooming Garden"
        next_level = xp + 100
        base_xp = xp

    progress = min((xp - base_xp) / (next_level - base_xp), 1.0) if next_level > base_xp else 1.0
    components.html(f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        body {{
            margin: 0;
            font-family: Arial, sans-serif;
            background: transparent;
        }}

        .garden-card {{
            background: linear-gradient(135deg, #fff0f6, #f0eaff, #e8f8f0);
            border: 2px solid #f5d8eb;
            border-radius: 25px;
            padding: 25px;
            text-align: center;
            box-shadow: 0 8px 25px rgba(190,140,190,0.15);
        }}

        .garden-title {{
            color: #805078;
            font-size: 27px;
            font-weight: 800;
        }}

        .garden-subtitle {{
            color: #a27a9b;
            font-size: 14px;
        }}

        .garden-plant {{
            font-size: 85px;
            display: inline-block;
            margin: 15px;
            animation: sway 3s ease-in-out infinite;
        }}

        .garden-mascot {{
            font-size: 48px;
            animation: float 2s ease-in-out infinite;
        }}

        .garden-message {{
            color: #885c86;
            font-weight: bold;
            margin: 12px;
        }}

        .garden-stats {{
            background: rgba(255,255,255,0.75);
            border-radius: 15px;
            padding: 14px;
            color: #805078;
            font-weight: bold;
            margin-top: 15px;
        }}

        .progress {{
            background: #ead9ed;
            height: 14px;
            border-radius: 20px;
            overflow: hidden;
            margin-top: 15px;
        }}

        .progress-fill {{
            height: 100%;
            width: {progress * 100}%;
            background: linear-gradient(90deg, #f5a5c8, #b99bea);
            border-radius: 20px;
        }}

        .sparkle {{
            display: inline-block;
            animation: twinkle 1.5s infinite;
            font-size: 23px;
        }}

        @keyframes sway {{
            0%, 100% {{ transform: rotate(-5deg); }}
            50% {{ transform: rotate(5deg) translateY(-8px); }}
        }}

        @keyframes float {{
            0%, 100% {{ transform: translateY(0); }}
            50% {{ transform: translateY(-10px); }}
        }}

        @keyframes twinkle {{
            0%, 100% {{ opacity: 0.4; }}
            50% {{ opacity: 1; }}
        }}
    </style>
    </head>

    <body>
        <div class="garden-card">
            <div class="sparkle">✨ 🌷 ✨</div>

            <div class="garden-title">
                My Little Study Garden
            </div>

            <p class="garden-subtitle">
                Every little study session makes something beautiful grow!
            </p>

            <div class="garden-plant">{plant}</div>
            <div style="font-size:35px; margin:10px;">
    {"🌻" if xp >= 50 else ""}
    {"🦋" if xp >= 100 else ""}
    {"🏡" if xp >= 150 else ""}
    {"🌈" if xp >= 200 else ""}
</div>

            <div class="garden-title">{stage}</div>

            <div class="garden-mascot">🐰</div>

            <div class="garden-message">
                Your little garden believes in you! 💗
            </div>

            <div class="garden-stats">
                🌟 {xp} Garden XP &nbsp; | &nbsp;
                🌼 {completed} Tasks Completed
            </div>

            <div class="progress">
                <div class="progress-fill"></div>
            </div>

            <p style="color:#885c86; font-size:13px;">
                🌱 Next garden milestone: {next_level} XP
            </p>
        </div>
    </body>
    </html>
    """, height=440, scrolling=False)


    # 🌷 GARDEN DECORATION REWARDS
    decorations = [
        ("🌻", "Sunflower", 50),
        ("🦋", "Butterflies", 100),
        ("🏡", "Tiny Cottage", 150),
        ("🌈", "Rainbow", 200),
    ]

    st.markdown("### 🎁 Your Garden Rewards")
    st.caption("Complete study tasks to earn XP and unlock decorations!")

    reward_html = ""

    for emoji, name, required_xp in decorations:
        if xp >= required_xp:
            status = "✨ Unlocked!"
            style = "background:#fff0f6; border:2px solid #f3b5d0;"
        else:
            status = f"🔒 {required_xp - xp} XP more needed"
            style = "background:#f5f0f7; border:2px dashed #d8c5df;"

        reward_html += f"""
        <div style="display:inline-block; width:135px; padding:15px;
                    margin:6px; border-radius:18px; text-align:center;
                    {style}">
            <div style="font-size:35px;">{emoji}</div>
            <b>{name}</b>
            <div style="font-size:12px; margin-top:6px;">{status}</div>
        </div>
        """

    st.markdown(reward_html, unsafe_allow_html=True)
    # 🐰 DAILY ROTATING GARDEN QUEST
    st.markdown("### 🎯 Today's Little Mission")

    daily_quests = [
        {
            "name": "Bunny's Study Sprint",
            "emoji": "🐰",
            "description": "Complete 1 study task today!",
            "goal": 1,
            "reward": 15,
        },
        {
            "name": "Flower Power",
            "emoji": "🌻",
            "description": "Complete 2 study tasks today!",
            "goal": 2,
            "reward": 20,
        },
        {
            "name": "Garden Guardian",
            "emoji": "🦋",
            "description": "Complete 3 study tasks today!",
            "goal": 3,
            "reward": 30,
        },
    ]

    # Rotate the quest automatically each day
    quest_index = date.today().toordinal() % len(daily_quests)
    quest = daily_quests[quest_index]

    today_completed = database.get_today_completed_tasks(student_id)

    progress = min(today_completed / quest["goal"], 1.0)

    with st.container(border=True):
        st.markdown(
            f"## {quest['emoji']} {quest['name']}"
        )

        st.write(quest["description"])

        st.progress(
            progress,
            text=f"{min(today_completed, quest['goal'])}/{quest['goal']} tasks completed"
        )

        st.markdown(
            f"🎁 **Quest Reward: +{quest['reward']} XP**"
        )

        if today_completed >= quest["goal"]:
            reward_claimed = database.claim_daily_quest_reward(
                student_id,
                quest["reward"]
            )

            if reward_claimed:
                st.balloons()
                st.success(
                    f"Quest completed! +{quest['reward']} bonus XP! 🌸"
                )
            else:
                st.success(
                    "Quest completed! Your garden is proud of you! 🐰"
                )
                st.caption("Today's bonus reward has already been collected.")

        else:
            remaining = quest["goal"] - today_completed

            st.info(
                f"🌱 Just {remaining} more task(s) to complete your quest!"
            )

            st.caption(
                "Keep growing, little learner. Your garden believes in you! 💗"
            )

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

    st.subheader("📚 My Study Tasks")

    saved_plans = database.get_study_plans(student_id)

    pending_plans = [
        plan for plan in saved_plans
        if plan["status"] != "Completed"
    ]

    completed_plans = [
        plan for plan in saved_plans
        if plan["status"] == "Completed"
    ]

    # 🌱 ACTIVE TASKS
    st.markdown("### 🌱 Active Tasks")

    if pending_plans:
        for plan in pending_plans:
            with st.container(border=True):
                st.markdown(f"**{plan['subject']}**")
                st.write(f"📖 Task: {plan['task']}")
                st.write(f"📅 Study Date: {plan['study_date']}")

                col1, col2 = st.columns(2)

                if col1.button(
                    "🌸 Complete (+10 XP)",
                    key=f"complete_plan_{plan['id']}"
                ):
                    success = database.complete_study_plan(
                        student_id, plan["id"]
                    )
                    if success:
                        st.balloons()
                        st.success("Your garden grew! +10 XP 🌷")
                    st.rerun()

                if col2.button(
                    "🗑️ Delete",
                    key=f"delete_plan_{plan['id']}"
                ):
                    database.delete_study_plan(
                        student_id, plan["id"]
                    )
                    st.rerun()
    else:
        st.info("Your active task garden is empty. Add a new task! 🌱")

    # 🌟 COMPLETED HISTORY
    with st.expander(
        f"🏆 Completed History ({len(completed_plans)})"
    ):
        if completed_plans:
            for plan in completed_plans:
                st.success(
                    f"🌸 {plan['subject']} — {plan['task']}"
                )
                st.caption(
                    f"Study Date: {plan['study_date']} | Completed"
                )
        else:
            st.caption("Your achievements will bloom here! 🌷")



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

    # Performance summary (four metric cards)
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Topics Attempted", summary["topics_attempted"])
    col2.metric("Overall Average", f"{summary['overall_average']}%")
    col3.metric("Strong Topics", len(summary["strong_topics"]))
    col4.metric("Topics to Improve", len(summary["weak_topics"]))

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

    # Score progression line chart
    st.subheader("📈 Score Progression")

    attempts = database.get_quiz_attempts(student["id"])

    if attempts:
        chronological = list(reversed(attempts))
        chart_data = [
            {
                "Attempt": index + 1,
                "Topic": attempt["topic"],
                "Score": float(attempt["percentage"]),
            }
            for index, attempt in enumerate(chronological)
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

        figure.update_traces(
            line=dict(width=3, shape="spline"),
            marker=dict(
                size=9,
                color="#b49cff",
                line=dict(width=2, color="#704cf5"),
            ),
            hovertemplate="Attempt %{x}<br>%{y:.1f}%<br>Topic: %{customdata[0]}<extra></extra>",
        )

        figure.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="#11182c",
            font_color="#c3c8dc",
            height=340,
            margin=dict(l=30, r=30, t=30, b=30),
            yaxis=dict(
                gridcolor="rgba(180,156,255,0.12)",
                zerolinecolor="rgba(180,156,255,0.25)",
            ),
            xaxis=dict(
                gridcolor="rgba(180,156,255,0.08)",
                tickmode="linear",
                tick0=1,
                dtick=max(1, len(chart_data) // 10),
            ),
            hoverlabel=dict(
                bgcolor="#1a1f3d",
                bordercolor="#9475ff",
                font_color="#f4f4ff",
            ),
        )

        st.plotly_chart(figure, use_container_width=True)
    else:
        st.info("No quiz attempts yet. Complete a quiz to see your score progression.")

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
                "performance": "Performance Level",
            },
            color_discrete_map={
                "Strong": "#4ade80",
                "Needs Revision": "#fbbf24",
                "Weak": "#fb7185",
            },
        )

        figure.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside",
        )

        figure.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="#11182c",
            font_color="#c3c8dc",
            height=400,
            margin=dict(l=30, r=30, t=30, b=30),
            yaxis=dict(
                gridcolor="rgba(180,156,255,0.12)",
                zerolinecolor="rgba(180,156,255,0.25)",
                range=[0, 100],
            ),
            xaxis=dict(
                gridcolor="rgba(180,156,255,0.08)",
            ),
            hoverlabel=dict(
                bgcolor="#1a1f3d",
                bordercolor="#9475ff",
                font_color="#f4f4ff",
            ),
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                font_color="#c3c8dc",
            ),
        )

        st.plotly_chart(figure, use_container_width=True)

        st.subheader("📋 Topic Performance Details")
        st.dataframe(topic_data, use_container_width=True)
    else:
        st.info("No topic performance data available.")

    st.divider()

    # Performance distribution donut chart
    st.subheader("🥊 Performance Distribution")

    performance = results["performance"]
    distribution = {"Strong": 0, "Needs Revision": 0, "Weak": 0}

    for topic, details in performance.items():
        level = details["performance"]
        if level in distribution:
            distribution[level] += 1

    total_topics = sum(distribution.values())

    if total_topics > 0:
        levels = [level for level, count in distribution.items() if count > 0]
        counts = [count for level, count in distribution.items() if count > 0]

        figure = px.pie(
            [{"Level": level, "Count": count} for level, count in zip(levels, counts)],
            names="Level",
            values="Count",
            color="Level",
            color_discrete_map={
                "Strong": "#4ade80",
                "Needs Revision": "#fbbf24",
                "Weak": "#fb7185",
            },
            hole=0.4,
        )

        figure.update_traces(
            textposition="inside",
            textinfo="percent+label",
            hoverinfo="label+value",
            marker=dict(line=dict(color="#0b1020", width=2)),
        )

        figure.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="#11182c",
            font_color="#c3c8dc",
            height=400,
            margin=dict(l=30, r=30, t=30, b=30),
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                font_color="#c3c8dc",
            ),
            hoverlabel=dict(
                bgcolor="#1a1f3d",
                bordercolor="#9475ff",
                font_color="#f4f4ff",
            ),
        )

        st.plotly_chart(figure, use_container_width=True)
    else:
        st.info("No topic performance data available.")

    st.divider()

    # Topics needing improvement (visual cards)
    st.subheader("⚠️ Topics Needing Improvement")

    if summary["weak_topics"]:
        improvement_cols = st.columns(min(len(summary["weak_topics"]), 4))
        for index, topic in enumerate(summary["weak_topics"]):
            with improvement_cols[index % len(improvement_cols)]:
                st.markdown(
                    f"""
                    <div class="lnv-stat-card">
                        <div class="lnv-stat-icon">⚠️</div>
                        <div class="lnv-stat-value">{html.escape(str(topic))}</div>
                        <div class="lnv-stat-label">Needs Improvement</div>
                        <div class="lnv-stat-sub">{html.escape(str(summary['recommendations'].get(topic, 'Revise the fundamentals and attempt another practice quiz.')))}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
    else:
        st.success("No weak topics identified!")

    st.divider()

    # Strong topics (visual cards)
    st.subheader("⭐ Strong Topics")

    if summary["strong_topics"]:
        strong_cols = st.columns(min(len(summary["strong_topics"]), 4))
        for index, topic in enumerate(summary["strong_topics"]):
            with strong_cols[index % len(strong_cols)]:
                st.markdown(
                    f"""
                    <div class="lnv-stat-card">
                        <div class="lnv-stat-icon">⭐</div>
                        <div class="lnv-stat-value">{html.escape(str(topic))}</div>
                        <div class="lnv-stat-label">Strong</div>
                        <div class="lnv-stat-sub">Great work — keep practising!</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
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
