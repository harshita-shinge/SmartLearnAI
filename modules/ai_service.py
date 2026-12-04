"""
Gemini AI service layer.

Single Responsibility: talk to the Gemini API and format prompts.
Domain callers (tutor, study_materials) depend on the `AiClient`
abstraction, not on `google.genai` directly (Dependency Inversion).
Prompt templates are data, so adding a new prompt type means adding
a new PromptTemplate, not new branching logic (Open/Closed).
"""

from __future__ import annotations

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


# --- Configuration ----------------------------------------------------------

class AiConfigurationError(Exception):
    """Raised when the AI client is not properly configured."""


@dataclass(frozen=True)
class AiConfig:
    """Immutable AI service configuration (read once from env)."""

    api_key: str
    model_name: str

    @classmethod
    def from_env(cls) -> "AiConfig":
        return cls(
            api_key=os.getenv("GEMINI_API_KEY", ""),
            model_name=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
        )


# --- Prompt templates -------------------------------------------------------

@dataclass(frozen=True)
class PromptTemplate:
    """A reusable prompt template with its variables."""

    system_instructions: str
    body_format: str

    def build(self, **variables) -> str:
        return self.system_instructions.format(**variables) + "\n\n" + self.body_format.format(**variables)


SUMMARIZE_PROMPT = PromptTemplate(
    system_instructions=(
        "You are an expert educational assistant.\n\n"
        "Summarize the following study material.\n\n"
        "Requirements:\n"
        "1. Give a clear introduction.\n"
        "2. Explain the important concepts.\n"
        "3. Highlight key points.\n"
        "4. Use simple student-friendly language.\n"
        "5. Include a short conclusion.\n"
        "6. Do not invent facts not present in the material."
    ),
    body_format="STUDY MATERIAL:\n\n{text}",
)

EXPLAIN_TOPIC_PROMPT = PromptTemplate(
    system_instructions=(
        "You are a friendly AI tutor.\n\n"
        "Explain this topic to a college student:\n\n"
        "{topic}\n\n"
        "Include:\n"
        "1. Definition\n"
        "2. Detailed explanation\n"
        "3. Simple example\n"
        "4. Important points\n"
        "5. Short conclusion\n\n"
        "Use beginner-friendly language."
    ),
    body_format="{topic}",
)

ANSWER_FROM_NOTES_PROMPT = PromptTemplate(
    system_instructions=(
        "You are SmartLearn AI, a helpful study assistant.\n\n"
        "Answer the student's question using the provided study material.\n\n"
        "Rules:\n"
        "1. Use the provided context as your source.\n"
        "2. Do not invent information.\n"
        "3. If the answer is not available in the context, clearly say so.\n"
        "4. Explain difficult concepts simply.\n"
        "5. Mention the relevant page numbers."
    ),
    body_format=(
        "STUDY MATERIAL:\n"
        "{context}\n\n"
        "STUDENT QUESTION:\n"
        "{question}\n\n"
        "ANSWER:"
    ),
)


# --- AI client abstraction --------------------------------------------------

class AiClient(ABC):
    """Port through which the app talks to any AI provider."""

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Return the AI's text answer for the given prompt."""


class GeminiClient(AiClient):
    """Google Gemini implementation of the AiClient port."""

    MAX_INPUT_CHARS = 15000

    def __init__(self, config: AiConfig) -> None:
        if not config.api_key:
            raise AiConfigurationError(
                "Gemini API key is missing. "
                "Please configure GEMINI_API_KEY in .env"
            )
        self._config = config

    def generate(self, prompt: str) -> str:
        try:
            # Imported lazily so the module loads even without google-genai
            from google import genai
        except ImportError as error:
            raise AiConfigurationError(
                "google-genai is not installed. Run: pip install google-genai"
            ) from error

        try:
            client = genai.Client(api_key=self._config.api_key)
            response = client.models.generate_content(
                model=self._config.model_name,
                contents=prompt,
            )
        except Exception as error:
            raise RuntimeError(f"Gemini API error: {error}") from error

        answer = response.text

        if not answer:
            return "The AI did not return a text response."

        return answer


# --- Public high-level API --------------------------------------------------

def _truncate(text: str, limit: int) -> str:
    return text[:limit]


def generate_ai_response(prompt: str, client: AiClient | None = None) -> str:
    """Generate a response using the default Gemini client (or an injected one)."""
    return (client or GeminiClient(AiConfig.from_env())).generate(prompt)


def summarize_notes(text: str, client: AiClient | None = None) -> str:
    prompt = SUMMARIZE_PROMPT.build(
        text=_truncate(text, GeminiClient.MAX_INPUT_CHARS)
    )
    return generate_ai_response(prompt, client)


def explain_topic(topic: str, client: AiClient | None = None) -> str:
    prompt = EXPLAIN_TOPIC_PROMPT.build(topic=topic)
    return generate_ai_response(prompt, client)


def answer_from_notes(
    question: str,
    relevant_chunks: list,
    client: AiClient | None = None,
) -> str:
    context = "\n\n".join(
        f"Page {chunk['page']}: {chunk['text']}"
        for chunk in relevant_chunks
    )
    prompt = ANSWER_FROM_NOTES_PROMPT.build(context=context, question=question)
    return generate_ai_response(prompt, client)
