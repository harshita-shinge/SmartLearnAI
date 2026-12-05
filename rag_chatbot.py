
import os
import hashlib
from io import BytesIO

import streamlit as st
import numpy as np
import faiss

from pypdf import PdfReader
from dotenv import load_dotenv
from groq import Groq
from sentence_transformers import SentenceTransformer


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="SmartLearnAI",
    page_icon="📚",
    layout="wide"
)

st.title("📚 SmartLearnAI")
st.subheader("Your Personal AI Study Assistant")

st.write(
    "Upload your PDF and chat with your AI study assistant."
)


# --------------------------------------------------
# 2. GROQ API CONFIGURATION
# --------------------------------------------------

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("Groq API key not found. Please check your .env file.")
    st.stop()

client = Groq(api_key=api_key)

MODEL_NAME = "openai/gpt-oss-20b"


# --------------------------------------------------
# 3. LOAD EMBEDDING MODEL
# --------------------------------------------------

@st.cache_resource
def load_embedding_model():
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )


# --------------------------------------------------
# 4. TEXT CHUNKING
# --------------------------------------------------

def split_text_into_chunks(text, chunk_size=180, overlap=40):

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
# 5. PDF TEXT EXTRACTION
# --------------------------------------------------

def process_pdf(pdf_bytes, embedding_model):

    pdf_reader = PdfReader(BytesIO(pdf_bytes))

    extracted_text = ""

    for page in pdf_reader.pages:
        extracted_text += (page.extract_text() or "") + "\n"

    if not extracted_text.strip():
        raise ValueError(
            "No readable text found. Please upload a text-based PDF."
        )

    chunks = split_text_into_chunks(extracted_text)

    embeddings = embedding_model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    return extracted_text, chunks, index


# --------------------------------------------------
# 6. RETRIEVE RELEVANT PDF INFORMATION
# --------------------------------------------------

def retrieve_information(
    question,
    chunks,
    index,
    embedding_model
):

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
        min(3, len(chunks))
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx >= 0:
            results.append(chunks[idx])

    return "\n\n".join(results)


# --------------------------------------------------
# 7. LANGUAGE-AWARE GROQ AI RESPONSE
# --------------------------------------------------

def generate_ai_response(
    question,
    context="",
    history=None
):

    system_prompt = """
    You are SmartLearnAI, a friendly, intelligent and helpful
    AI study tutor.

    LANGUAGE INSTRUCTIONS - VERY IMPORTANT:

    1. Detect the language of the user's latest question.
    2. If the user writes in English, reply in English.
    3. If the user writes in Marathi, reply in Marathi.
    4. If the user writes in Hindi, reply in Hindi.
    5. Use Devanagari script for Marathi and Hindi.
    6. Do not reply in Marathi when the user asks in Hindi.
    7. Do not reply in Hindi when the user asks in Marathi.
    8. Do not mix languages unless the user requests it.
    9. If the user asks for a particular language, follow that request.
    10. Keep explanations simple, clear and student-friendly.

    PDF INSTRUCTIONS:

    1. Use the provided PDF context when the question is about
       the uploaded PDF.
    2. If the answer is not available in the PDF context,
       clearly say that it was not found in the uploaded notes.
    3. Never invent information and claim it came from the PDF.
    4. For greetings and general questions, answer normally.
       Do not force the PDF context into unrelated answers.

    CONVERSATION:

    Remember the recent conversation history.
    Answer naturally and help students understand concepts.
    """

    if context:

        user_prompt = f"""
        Retrieved information from the uploaded PDF:

        {context}

        User's latest question:

        {question}

        Use the PDF information only if the question is
        related to the uploaded notes.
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

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0.3,
        max_tokens=1500
    )

    return response.choices[0].message.content


# --------------------------------------------------
# 8. SESSION STATE
# --------------------------------------------------

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "pdf_hash" not in st.session_state:
    st.session_state.pdf_hash = None

if "extracted_text" not in st.session_state:
    st.session_state.extracted_text = ""

if "chunks" not in st.session_state:
    st.session_state.chunks = []

if "faiss_index" not in st.session_state:
    st.session_state.faiss_index = None


# --------------------------------------------------
# 9. PDF UPLOAD
# --------------------------------------------------

st.header("📄 Upload Your PDF")

uploaded_file = st.file_uploader(
    "Choose your PDF file",
    type=["pdf"]
)

if uploaded_file is not None:

    pdf_bytes = uploaded_file.getvalue()

    current_hash = hashlib.sha256(
        pdf_bytes
    ).hexdigest()

    if current_hash != st.session_state.pdf_hash:

        try:

            with st.spinner(
                "Loading AI model and processing PDF..."
            ):

                embedding_model = load_embedding_model()

                extracted_text, chunks, index = process_pdf(
                    pdf_bytes,
                    embedding_model
                )

                st.session_state.extracted_text = extracted_text
                st.session_state.chunks = chunks
                st.session_state.faiss_index = index
                st.session_state.pdf_hash = current_hash
                st.session_state.chat_history = []

            st.success(
                "PDF uploaded and processed successfully!"
            )

        except Exception as e:

            st.error("Unable to process the PDF.")
            st.exception(e)
            st.stop()

    else:

        st.success("PDF is ready for chatting!")


# --------------------------------------------------
# 10. DISPLAY EXTRACTED PDF TEXT
# --------------------------------------------------

if st.session_state.extracted_text:

    with st.expander("📖 View Extracted PDF Text"):

        st.text_area(
            "PDF Content",
            st.session_state.extracted_text,
            height=250
        )

    st.info(
        f"PDF processed successfully! "
        f"Total text chunks: {len(st.session_state.chunks)}"
    )


# --------------------------------------------------
# 11. AI NOTES SUMMARY
# --------------------------------------------------

st.divider()

st.header("📝 AI Notes Summary")

if st.button(
    "Generate AI Summary",
    disabled=not bool(st.session_state.extracted_text)
):

    try:

        with st.spinner("Generating AI summary..."):

            summary_prompt = f"""
            Create a clear and easy-to-understand study summary
            of the following PDF notes.

            Include important points and key concepts.

            Respond in English.

            PDF NOTES:

            {st.session_state.extracted_text[:12000]}
            """

            summary = generate_ai_response(
                summary_prompt
            )

        st.success("Summary generated successfully!")
        st.write(summary)

    except Exception as e:

        st.error("Unable to generate summary.")
        st.exception(e)


# --------------------------------------------------
# 12. AI CHATBOT
# --------------------------------------------------

st.divider()

st.header("🤖 Chat with SmartLearnAI")

st.write(
    "Ask questions about your PDF or have a normal conversation!"
)

st.caption(
    "Supports English, Marathi and Hindi."
)


# Display chat history

for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input

question = st.chat_input(
    "Ask me anything..."
)


if question:

    previous_history = st.session_state.chat_history.copy()

    try:

        with st.spinner("SmartLearnAI is thinking..."):

            context = ""

            if st.session_state.faiss_index is not None:

                embedding_model = load_embedding_model()

                context = retrieve_information(
                    question,
                    st.session_state.chunks,
                    st.session_state.faiss_index,
                    embedding_model
                )

            answer = generate_ai_response(
                question,
                context,
                previous_history
            )

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

    except Exception as e:

        st.error("Unable to generate a response.")
        st.exception(e)

    st.rerun()


# --------------------------------------------------
# 13. CLEAR CHAT HISTORY
# --------------------------------------------------

if st.button("🗑️ Clear Chat History"):

    st.session_state.chat_history = []

    st.rerun()
