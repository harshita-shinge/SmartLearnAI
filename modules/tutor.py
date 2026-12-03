
from modules.pdf_processor import retrieve_relevant_chunks
from modules.ai_service import (
    answer_from_notes,
    explain_topic
)


def ask_from_pdf(question, chunks):

    if not question.strip():
        return "Please enter a question."

    relevant_chunks = retrieve_relevant_chunks(
        question,
        chunks,
        top_k=4
    )

    if not relevant_chunks:
        return (
            "I could not find relevant information "
            "in your uploaded notes."
        )

    return answer_from_notes(
        question,
        relevant_chunks
    )


def ask_general_tutor(question):

    if not question.strip():
        return "Please enter a question."

    return explain_topic(question)
