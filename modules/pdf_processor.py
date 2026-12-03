
from io import BytesIO

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def extract_pdf_text(uploaded_file):
    """
    Extract text from an uploaded PDF.
    Returns text with page numbers.
    """

    pdf_bytes = uploaded_file.getvalue()
    reader = PdfReader(BytesIO(pdf_bytes))

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "page": page_number,
                "text": text.strip()
            })

    if not pages:
        raise ValueError(
            "No readable text found. "
            "The PDF may be scanned or image-based."
        )

    return pages


def create_chunks(pages, chunk_size=1200, overlap=200):
    """
    Divide extracted PDF text into smaller chunks.
    """

    chunks = []

    for page in pages:
        text = page["text"]
        start = 0

        while start < len(text):
            end = start + chunk_size

            chunk_text = text[start:end]

            if chunk_text.strip():
                chunks.append({
                    "page": page["page"],
                    "text": chunk_text
                })

            start += chunk_size - overlap

    return chunks


def retrieve_relevant_chunks(
    question,
    chunks,
    top_k=4
):
    """
    Find the most relevant PDF chunks
    using TF-IDF and cosine similarity.
    """

    if not chunks:
        return []

    documents = [chunk["text"] for chunk in chunks]

    vectorizer = TfidfVectorizer(
        stop_words="english"
    )

    document_vectors = vectorizer.fit_transform(
        documents
    )

    question_vector = vectorizer.transform(
        [question]
    )

    similarities = cosine_similarity(
        question_vector,
        document_vectors
    ).flatten()

    best_indices = similarities.argsort()[-top_k:][::-1]

    results = []

    for index in best_indices:
        if similarities[index] > 0:
            result = chunks[index].copy()
            result["similarity"] = float(
                similarities[index]
            )
            results.append(result)

    return results
