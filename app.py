"""
SmartLearnAI — Streamlit entry point.

This file is now a thin presentation layer. It contains no parsing,
summarization, or retrieval logic; that all lives in the `core` package:

  core/pdf_extractor.py  — PDF text extraction (Strategy pattern)
  core/summarizer.py     — extractive summarization
  core/qa_engine.py      — keyword retrieval QA + chat state
"""

from __future__ import annotations

import streamlit as st

from core.pdf_extractor import PdfExtractionError, PdfTextExtractor
from core.qa_engine import ChatSession, NotesQaEngine
from core.summarizer import Summarizer

# --- Page configuration ---------------------------------------------------
st.set_page_config(
    page_title="SmartLearnAI",
    page_icon="📚",
    layout="wide",
)

st.title("📚 SmartLearnAI")
st.subheader("Your Personal AI Study Assistant")
st.write("Upload your PDF notes to get started.")

# --- Session state --------------------------------------------------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


def render_pdf_content(text: str) -> None:
    """Show the extracted text in a collapsible viewer."""
    with st.expander("View Extracted PDF Text"):
        st.text_area("Your PDF Content", text, height=300)


def render_summary_section(notes_text: str) -> None:
    """Summarization panel (original extractive heuristic preserved)."""
    st.header("📝 Notes Summary")

    if st.button("Generate Summary"):
        summarizer = Summarizer(max_sentences=5)
        summary = summarizer.summarize(notes_text)
        st.success("Summary generated successfully!")
        st.write(summary)


def render_chat_section(notes_text: str) -> None:
    """QA panel: ask questions against the notes and show chat history."""
    st.header("🤖 Ask Questions from Your Notes")

    qa_engine = NotesQaEngine(notes_text)

    with st.form("chat_form", clear_on_submit=True):
        question = st.text_input("Enter your question about the PDF")
        ask_button = st.form_submit_button("Ask AI")

    if ask_button:
        if question.strip():
            answer = qa_engine.answer(question)
            st.session_state.chat_history.append(
                {"question": question, "answer": answer}
            )
        else:
            st.warning("Please enter your question.")

    st.subheader("💬 Chat History")
    for chat in st.session_state.chat_history:
        st.markdown("**You:** " + chat["question"])
        st.markdown("**SmartLearnAI:** " + chat["answer"])
        st.divider()

    if st.button("Clear Chat History"):
        st.session_state.chat_history = []
        st.rerun()


def render_uploaded_document(uploaded_file) -> None:
    """Full pipeline for an uploaded PDF: extract, then render panels."""
    try:
        notes_text = PdfTextExtractor(uploaded_file).extract()
    except PdfExtractionError as exc:
        st.warning(str(exc))
        return

    st.success("PDF uploaded successfully!")
    render_pdf_content(notes_text)
    st.divider()
    render_summary_section(notes_text)
    st.divider()
    render_chat_section(notes_text)


# --- Main flow ------------------------------------------------------------
uploaded_file = st.file_uploader("Upload your PDF", type=["pdf"])

if uploaded_file is not None:
    try:
        render_uploaded_document(uploaded_file)
    except Exception as error:  # last-resort safety net
        st.error("Unable to process this PDF.")
        st.exception(error)
