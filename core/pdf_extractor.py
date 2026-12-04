"""
PDF text extraction.

Single Responsibility: turn an uploaded PDF into plain text.
It knows nothing about Streamlit or about how the text will be used.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from pypdf import PdfReader


class DocumentExtractor(ABC):
    """Abstract source of document text (Open/Closed: add formats freely)."""

    @abstractmethod
    def extract(self) -> str:
        """Return the full text of the document."""


class PdfTextExtractor(DocumentExtractor):
    """Extracts text from a file-like object containing a PDF."""

    def __init__(self, file_obj) -> None:
        # Accepts any object exposing read() (Streamlit uploader, open file, BytesIO)
        self._file_obj = file_obj

    def extract(self) -> str:
        try:
            reader = PdfReader(self._file_obj)
            text = "".join(page.extract_text() or "" for page in reader.pages)
        except Exception:
            # Re-raise as a domain error so the UI layer never sees
            # pypdf internals directly.
            raise PdfExtractionError("Unable to read this PDF file.") from None

        if not text.strip():
            raise PdfExtractionError(
                "No readable text found in this PDF. Please upload a text-based PDF."
            )

        return text


class PdfExtractionError(Exception):
    """Raised when a PDF cannot be read or contains no extractable text."""
