"""
Reusable RAG chatbot service for Learnova AI.

Contains chatbot logic only.
No Streamlit UI components.
"""

import os
from functools import lru_cache
from io import BytesIO

import faiss
import numpy as np

from dotenv import load_dotenv
from groq import Groq
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from modules.pdf_processor import PdfTextExtractor, TextChunker


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

MODEL_NAME = "openai/gpt-oss-20b"


# --------------------------------------------------
# GROQ CLIENT
# --------------------------------------------------

@lru_cache(maxsize=1)
def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is not configured.")

    return Groq(api_key=api_key)


# --------------------------------------------------
# EMBEDDING MODEL
# --------------------------------------------------

@lru_cache(maxsize=1)
def load_embedding_model():
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )


# --------------------------------------------------
# TEXT CHUNKING
# --------------------------------------------------

def split_text_into_chunks(
    text,
    chunk_size=180,
    overlap=40
):
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be non-negative and smaller than chunk_size."
        )

    words = text.split()
    chunks = []

    start = 0

    while start < len(words):
        end = start + chunk_size

        chunk = " ".join(words[start:end])

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# --------------------------------------------------
# PDF PROCESSING
# --------------------------------------------------

def process_pdf(pdf_bytes, embedding_model=None):
    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    embedding_model = (
        embedding_model or load_embedding_model()
    )

    # Reuse the existing PDF extraction pipeline.
    pdf_file = BytesIO(pdf_bytes)
    pages = PdfTextExtractor(pdf_file).extract()

    extracted_text = "\n\n".join(
        page.text for page in pages
    )

    # Reuse the existing chunking pipeline.
    page_chunks = TextChunker(
        chunk_size=1200,
        overlap=200
    ).chunk(pages)

    chunks = [
        chunk.text for chunk in page_chunks
    ]

    if not chunks:
        raise ValueError(
            "No readable text chunks could be created."
        )

    embeddings = embedding_model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    index = faiss.IndexFlatIP(
        embeddings.shape[1]
    )

    index.add(embeddings)

    return extracted_text, chunks, index

# --------------------------------------------------
# INFORMATION RETRIEVAL
# --------------------------------------------------

def retrieve_information(
    question,
    chunks,
    index,
    embedding_model=None,
    top_k=3,
    min_score=0.40
):
    if not chunks or index is None:
        return ""

    embedding_model = (
        embedding_model or load_embedding_model()
    )

    query_embedding = embedding_model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    scores, indices = index.search(
        query_embedding,
        min(top_k, len(chunks))
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):
        if idx >= 0 and score >= min_score:
            results.append(chunks[idx])

    return "\n\n".join(results)

# --------------------------------------------------
# AI RESPONSE GENERATION
# --------------------------------------------------

def generate_ai_response(
    question,
    context="",
    history=None,
    pdf_uploaded=False
):

    system_prompt = """
    You are Learnova AI, a friendly and intelligent
    AI study tutor.

    LANGUAGE INSTRUCTIONS:

    1. Detect the language of the latest question.
    2. Reply in English, Hindi or Marathi accordingly.
    3. Use Devanagari script for Hindi and Marathi.
    4. Do not mix languages unless requested.
    5. Keep explanations simple and student-friendly.

    PDF INSTRUCTIONS:

    1. If relevant PDF context is available, use it to
       answer questions related to the uploaded notes.
    2. If the question is unrelated to the uploaded PDF,
       answer using your general knowledge.
    3. If a question appears to concern the PDF but its
       answer is unavailable in the retrieved context,
       clearly explain that it was not found in the notes.
    4. Never present general knowledge as information
       extracted from the uploaded PDF.
    5. When no PDF is uploaded, answer general questions
       normally.

    CONVERSATION:

    Remember recent conversation history.
    Explain concepts clearly and naturally.
    """

    if context:
        user_prompt = f"""
        Retrieved information from uploaded notes:

        {context}

        Latest question:

        {question}

        Use the retrieved information when relevant.
        """
    else:
        user_prompt = question

    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    if history:
        messages.extend(history[-6:])

    messages.append({
        "role": "user",
        "content": user_prompt
    })

    response = get_groq_client().chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0.3,
        max_tokens=1500
    )

    return response.choices[0].message.content


# --------------------------------------------------
# AI NOTES SUMMARY
# --------------------------------------------------

def generate_summary(pdf_text):

    if not pdf_text or not pdf_text.strip():
        raise ValueError("No PDF text available to summarize.")

    summary_prompt = f"""
    Create a clear and easy-to-understand study summary
    of the following PDF notes.

    Include:
    - Important concepts
    - Key points
    - Important definitions
    - Main takeaways

    Respond in English.

    PDF NOTES:

    {pdf_text[:12000]}
    """

    return generate_ai_response(summary_prompt)