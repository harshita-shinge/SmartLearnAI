"""
AI-powered quiz generation for Learnova AI.
Uses Groq to generate MCQs from a topic and optional PDF notes.
"""

import json
import os
import re

from dotenv import load_dotenv
from groq import Groq

load_dotenv()


class QuizGenerationError(Exception):
    """Raised when quiz generation fails."""


class GroqQuizGenerator:
    MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    QUESTION_COUNT = 5
    MAX_CONTEXT_CHARS = 12000

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise QuizGenerationError(
                "GROQ_API_KEY is missing from the .env file."
            )

        self.client = Groq(api_key=api_key)

    def generate(self, topic, notes=""):
        topic = topic.strip()

        if not topic:
            raise QuizGenerationError("Please enter a quiz topic.")

        notes = notes[:self.MAX_CONTEXT_CHARS]

        prompt = f"""
You are an expert college-level question paper setter.

Generate exactly {self.QUESTION_COUNT} multiple-choice questions.

TOPIC:
{topic}

STUDY NOTES:
{notes if notes else "No study notes provided. Use your knowledge of the topic."}

REQUIREMENTS:
1. Generate exactly 5 questions.
2. Each question must have exactly 4 options.
3. Only one option must be correct.
4. Questions must be relevant to the given topic.
5. Avoid duplicate questions.
6. If study notes are provided, base the questions on those notes.
7. Do not include explanations.
8. Return valid JSON only.

Use this exact JSON structure:

{{
    "questions": [
        {{
            "question": "Question text",
            "options": [
                "Option A",
                "Option B",
                "Option C",
                "Option D"
            ],
            "correct_answer": "Option A"
        }}
    ]
}}
"""

        for attempt in range(2):
            try:
                response = self.client.chat.completions.create(
                    model=self.MODEL,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You generate accurate educational MCQs. "
                                "Always return valid JSON. "
                                "Every question must have four distinct options."
                            ),
                        },
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.2,
                    response_format={"type": "json_object"},
                )

                content = response.choices[0].message.content

                if not content:
                    raise QuizGenerationError(
                        "The AI returned an empty response."
                    )

                data = json.loads(content)

                return self._validate_questions(data)

            except QuizGenerationError as error:
                if attempt == 0:
                    continue
                raise error

            except Exception as error:
                raise QuizGenerationError(
                    f"Quiz generation failed: {error}"
                ) from error

        raise QuizGenerationError(
            "Unable to generate a valid quiz. Please try again."
        )

    def _validate_questions(self, data):
        questions = data.get("questions")

        if not isinstance(questions, list):
            raise QuizGenerationError(
                "Invalid AI response: questions list not found."
            )

        if len(questions) != self.QUESTION_COUNT:
            raise QuizGenerationError(
                "AI did not generate exactly five questions. "
                "Please try again."
            )

        validated = []
        seen_questions = set()

        for question in questions:
            if not isinstance(question, dict):
                raise QuizGenerationError("Invalid question format.")

            text = question.get("question")
            options = question.get("options")
            correct = question.get("correct_answer")

            if not isinstance(text, str) or not text.strip():
                raise QuizGenerationError("A question is empty.")

            if not isinstance(options, list) or len(options) != 4:
                raise QuizGenerationError(
                    "Each question must have exactly four options."
                )

            if not all(
                isinstance(option, str) and option.strip()
                for option in options
            ):
                raise QuizGenerationError("Invalid answer options.")

            if len(set(options)) != 4:
                raise QuizGenerationError(
                    "A question contains duplicate options."
                )

            if correct not in options:
                raise QuizGenerationError(
                    "Correct answer does not match any option."
                )

            normalized = re.sub(r"\W+", " ", text.lower()).strip()

            if normalized in seen_questions:
                raise QuizGenerationError(
                    "Duplicate questions were generated."
                )

            seen_questions.add(normalized)

            validated.append({
                "question": text.strip(),
                "options": options,
                "correct_answer": correct,
            })

        return validated


def generate_quiz(topic, notes=""):
    """Public function used by the Streamlit application."""
    return GroqQuizGenerator().generate(topic, notes)