"""
PDF processing pipeline: extraction, chunking, and retrieval.

Layered so each concern is independently testable and replaceable
(Open/Closed): swap `TfidfRetriever` for an embedding-based retriever
without touching extraction or chunking.

Note: keeps the original module-level function signatures
(`extract_pdf_text`, `create_chunks`, `retrieve_relevant_chunks`)
as thin delegating wrappers so all existing imports and tests
continue to work unchanged.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from io import BytesIO
from typing import Dict, List

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# --- Domain models ---------------------------------------------------------

@dataclass(frozen=True)
class Page:
    """One readable page of a PDF."""
    page: int
    text: str


@dataclass(frozen=True)
class Chunk:
    """A retrievable slice of a page."""
    page: int
    text: str
    similarity: float = field(default=0.0)


# --- Exceptions ------------------------------------------------------------

class PdfProcessingError(Exception):
    """Raised when a PDF cannot be read or contains no extractable text."""


# --- Extraction ------------------------------------------------------------

class DocumentExtractor(ABC):
    """Abstract source of document text (Strategy pattern)."""

    @abstractmethod
    def extract(self) -> List[Page]:
        """Return the readable pages of the document."""


class PdfTextExtractor(DocumentExtractor):
    """Extracts readable pages from a file-like object containing a PDF."""

    def extract(self) -> List[Page]:
        return self.extract_pages(self._file_obj)

    def __init__(self, file_obj) -> None:
        self._file_obj = file_obj

    @staticmethod
    def extract_pages(file_obj) -> List[Page]:
        try:
            pdf_bytes = file_obj.getvalue()
            reader = PdfReader(BytesIO(pdf_bytes))
        except PdfProcessingError:
            raise
        except Exception as error:
            raise PdfProcessingError(f"Unable to read this PDF file: {error}") from error

        pages: List[Page] = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()

            if text:
                pages.append(Page(page=page_number, text=text))

        if not pages:
            raise PdfProcessingError(
                "No readable text found. "
                "The PDF may be scanned or image-based."
            )

        return pages


# --- Chunking --------------------------------------------------------------

class TextChunker:
    """Divides page text into overlapping chunks."""

    def __init__(self, chunk_size: int = 1200, overlap: int = 200) -> None:
        if overlap >= chunk_size:
            raise ValueError("overlap must be smaller than chunk_size")
        self._chunk_size = chunk_size
        self._overlap = overlap

    def chunk(self, pages: List[Page]) -> List[Chunk]:
        chunks: List[Chunk] = []

        for page in pages:
            start = 0
            text = page.text

            while start < len(text):
                piece = text[start : start + self._chunk_size]

                if piece.strip():
                    chunks.append(Chunk(page=page.page, text=piece))

                start += self._chunk_size - self._overlap

        return chunks


# --- Retrieval -------------------------------------------------------------

class ChunkRetriever(ABC):
    """Ranks chunks against a question (Strategy pattern)."""

    @abstractmethod
    def retrieve(self, question: str, chunks: List[Chunk], top_k: int = 4) -> List[Chunk]:
        """Return the top_k most relevant chunks with similarity scores."""


class TfidfRetriever(ChunkRetriever):
    """TF-IDF + cosine similarity retriever."""

    def retrieve(self, question: str, chunks: List[Chunk], top_k: int = 4) -> List[Chunk]:
        if not chunks:
            return []

        documents = [chunk.text for chunk in chunks]
        vectorizer = TfidfVectorizer(stop_words="english")

        document_vectors = vectorizer.fit_transform(documents)
        question_vector = vectorizer.transform([question])

        similarities = cosine_similarity(
            question_vector, document_vectors
        ).flatten()

        best_indices = similarities.argsort()[-top_k:][::-1]

        results = [
            chunks[index].__class__(
                page=chunks[index].page,
                text=chunks[index].text,
                similarity=float(similarities[index]),
            )
            for index in best_indices
            if similarities[index] > 0
        ]

        return results


# --- Backward-compatible function API --------------------------------------

def extract_pdf_text(uploaded_file) -> List[Dict]:
    """Extract text from an uploaded PDF. Returns dicts with page numbers."""
    return [page.__dict__ for page in PdfTextExtractor.extract_pages(uploaded_file)]


def create_chunks(pages: List[Dict], chunk_size: int = 1200, overlap: int = 200) -> List[Dict]:
    """Divide extracted PDF text into smaller chunks."""
    page_models = [Page(**page) if isinstance(page, dict) else page for page in pages]
    return [chunk.__dict__ for chunk in TextChunker(chunk_size, overlap).chunk(page_models)]


def retrieve_relevant_chunks(
    question: str,
    chunks: List[Dict],
    top_k: int = 4,
) -> List[Dict]:
    """
    Find the most relevant PDF chunks
    using TF-IDF and cosine similarity.
    """
    chunk_models = [Chunk(**chunk) if isinstance(chunk, dict) else chunk for chunk in chunks]
    return [chunk.__dict__ for chunk in TfidfRetriever().retrieve(question, chunk_models, top_k)]
