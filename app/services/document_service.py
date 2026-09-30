"""PDF/DOCX text extraction and document-integrity hashing."""
from __future__ import annotations

import hashlib
import io
from dataclasses import dataclass
from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader


class UnsupportedDocumentType(ValueError):
    pass


@dataclass(frozen=True)
class ExtractedDocument:
    text: str
    sha256: str


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _extract_pdf(data: bytes) -> str:
    reader = PdfReader(io.BytesIO(data))
    pages_text = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages_text)


def _extract_docx(data: bytes) -> str:
    doc = DocxDocument(io.BytesIO(data))
    return "\n".join(p.text for p in doc.paragraphs)


def extract_document(filename: str, data: bytes) -> ExtractedDocument:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        text = _extract_pdf(data)
    elif suffix == ".docx":
        text = _extract_docx(data)
    else:
        raise UnsupportedDocumentType(f"Unsupported document type: {suffix!r}. Use .pdf or .docx.")

    # Clean encoding artifacts commonly found in PDF/DOCX extractions
    text = text.replace("\ufffd", "—").replace("\xa0", " ").replace("\x00", "")

    return ExtractedDocument(text=text, sha256=compute_sha256(data))


def extract_stored_document(document_path: str, filename: str) -> ExtractedDocument:
    """Re-extracts text from a document already saved to disk (as opposed
    to `extract_document`, which takes freshly-uploaded bytes)."""
    with open(document_path, "rb") as fh:
        data = fh.read()
    return extract_document(filename, data)
