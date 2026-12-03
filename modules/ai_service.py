
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.8-flash"
)


def get_client():

    if not API_KEY:
        raise ValueError(
            "Gemini API key is missing. "
            "Please configure GEMINI_API_KEY in .env"
        )

    return genai.Client(api_key=API_KEY)


def generate_ai_response(prompt):

    try:
        client = get_client()

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        answer = response.text

        if not answer:
            return "The AI did not return a text response."

        return answer

    except Exception as error:
        raise RuntimeError(
            f"Gemini API error: {error}"
        ) from error


def summarize_notes(text):

    prompt = f"""
    You are an expert educational assistant.

    Summarize the following study material.

    Requirements:
    1. Give a clear introduction.
    2. Explain the important concepts.
    3. Highlight key points.
    4. Use simple student-friendly language.
    5. Include a short conclusion.
    6. Do not invent facts not present in the material.

    STUDY MATERIAL:

    {text[:15000]}
    """

    return generate_ai_response(prompt)


def explain_topic(topic):

    prompt = f"""
    You are a friendly AI tutor.

    Explain this topic to a college student:

    {topic}

    Include:
    1. Definition
    2. Detailed explanation
    3. Simple example
    4. Important points
    5. Short conclusion

    Use beginner-friendly language.
    """

    return generate_ai_response(prompt)


def answer_from_notes(question, relevant_chunks):

    context = "\n\n".join([
        f"Page {chunk['page']}: {chunk['text']}"
        for chunk in relevant_chunks
    ])

    prompt = f"""
    You are SmartLearn AI, a helpful study assistant.

    Answer the student's question using the
    provided study material.

    Rules:
    1. Use the provided context as your source.
    2. Do not invent information.
    3. If the answer is not available in the
       context, clearly say so.
    4. Explain difficult concepts simply.
    5. Mention the relevant page numbers.

    STUDY MATERIAL:
    {context}

    STUDENT QUESTION:
    {question}

    ANSWER:
    """

    return generate_ai_response(prompt)
