"""
Tutor service layer.

Single Responsibility: decide which retrieval path (notes-based vs.
general explanation) and delegate to the AI client — no UI code here.
Validation and error strings are preserved from the original.
"""

from __future__ import annotations

from typing import Dict, List

from modules.ai_service import answer_from_notes, explain_topic
from modules.pdf_processor import retrieve_relevant_chunks

NO_QUESTION_MESSAGE = "Please enter a question."
NO_MATCH_MESSAGE = (
    "I could not find relevant information in your uploaded notes."
)


def _validate_question(question: str) -> str:
    """Raise no error; return a fallback message if the question is empty."""
    if not question.strip():
        return NO_QUESTION_MESSAGE
    return ""


def ask_from_pdf(question: str, chunks: List[Dict]) -> str:
    """Answer a question using TF-IDF retrieval over PDF chunks + Gemini."""
    invalid = _validate_question(question)
    if invalid:
        return invalid

    relevant_chunks = retrieve_relevant_chunks(question, chunks, top_k=4)

    if not relevant_chunks:
        return NO_MATCH_MESSAGE

    return answer_from_notes(question, relevant_chunks)


def ask_general_tutor(question: str) -> str:
    """Explain an arbitrary topic with Gemini."""
    invalid = _validate_question(question)
    if invalid:
        return invalid

    return explain_topic(question)
