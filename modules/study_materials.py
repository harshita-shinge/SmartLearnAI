"""
Streamlit UI for the Study Materials and AI Tutor pages.

Cleaner than the original:
  - PDF caching logic moved into a dedicated `PdfLibrary` helper (SRP).
  - AI calls wrapped in a single `_run_with_spinner` utility (DRY:
    the try/except/spinner block is no longer duplicated 3 times).
  - Same tabs, buttons, and session-state keys — behavior unchanged.
"""

from __future__ import annotations

from typing import Callable, List, Tuple

import streamlit as st

from modules.ai_service import summarize_notes
from modules.pdf_processor import create_chunks, extract_pdf_text
from modules.tutor import ask_from_pdf, ask_general_tutor


# --- PDF session cache ----------------------------------------------------------

class PdfLibrary:
    """Caches extracted pages/chunks in session state per uploaded file."""

    STATE_KEY_PAGES = "pdf_pages"
    STATE_KEY_CHUNKS = "pdf_chunks"
    STATE_KEY_FILE = "pdf_key"
    STATE_KEY_SUMMARY = "pdf_summary"

    @classmethod
    def load(cls, uploaded_file) -> Tuple[List[Dict], List[Dict]]:
        """Return (pages, chunks), extracting and caching if the file is new."""
        file_key = (
            uploaded_file.name,
            len(uploaded_file.getvalue()),
        )

        if st.session_state.get(cls.STATE_KEY_FILE) != file_key:
            pages = extract_pdf_text(uploaded_file)
            chunks = create_chunks(pages)

            st.session_state[cls.STATE_KEY_PAGES] = pages
            st.session_state[cls.STATE_KEY_CHUNKS] = chunks
            st.session_state[cls.STATE_KEY_FILE] = file_key

            st.success("PDF processed successfully!")

        return (
            st.session_state[cls.STATE_KEY_PAGES],
            st.session_state[cls.STATE_KEY_CHUNKS],
        )


# --- Small UI helpers (DRY) ------------------------------------------------------

def _run_with_spinner(message: str, action: Callable[[], str]) -> None:
    """Run an AI call with a spinner, showing the result or the error."""
    with st.spinner(message):
        try:
            st.markdown("### AI Answer" if "information" in message else "")
            st.write(action())
        except Exception as error:
            st.error(str(error))


# --- Pages ---------------------------------------------------------------------

def render_study_materials():
    st.title("📚 AI Study Assistant")
    st.write(
        "Upload your study notes and learn "
        "with your personal AI tutor."
    )

    uploaded_file = st.file_uploader(
        "Upload your PDF notes",
        type=["pdf"],
    )

    if uploaded_file is None:
        return

    try:
        pages, chunks = PdfLibrary.load(uploaded_file)
    except Exception as error:
        st.error(f"PDF processing failed: {error}")
        return

    st.info(
        f"Pages extracted: {len(pages)} | "
        f"Text chunks: {len(chunks)}"
    )

    tab_summary, tab_tutor = st.tabs([
        "📝 Summarize Notes",
        "💬 Ask AI Tutor",
    ])

    with tab_summary:
        if st.button("Generate Summary"):
            full_text = "\n".join(page["text"] for page in pages)
            st.session_state["pdf_summary"] = None  # clear while regenerating
            with st.spinner("Generating summary..."):
                try:
                    st.session_state["pdf_summary"] = summarize_notes(full_text)
                except Exception as error:
                    st.error(str(error))

        if st.session_state.get("pdf_summary"):
            st.markdown(st.session_state["pdf_summary"])

    with tab_tutor:
        question = st.text_input("Ask a question about your PDF")

        if st.button("Ask AI"):
            if not question.strip():
                st.warning("Enter a question first.")
            else:
                _run_with_spinner(
                    "Finding relevant information...",
                    lambda: ask_from_pdf(question, chunks),
                )


def render_general_tutor():
    st.title("🤖 AI Personal Tutor")

    question = st.text_area(
        "Enter the topic or question you want explained"
    )

    if st.button("Explain Topic"):
        if not question.strip():
            st.warning("Please enter a topic.")
        else:
            _run_with_spinner(
                "AI tutor is thinking...",
                lambda: ask_general_tutor(question),
            )
