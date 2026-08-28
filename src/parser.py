"""Extracts usable raw text from resume PDFs with a fallback parser."""

from pathlib import Path
from typing import Optional


def _has_usable_text(text: str) -> bool:
    """Return whether extracted text contains more than PDF extraction noise."""
    return len("".join(text.split())) >= 20


def parse_resume(path: Path) -> Optional[str]:
    """Extract raw text from a resume PDF, or return ``None`` on failure."""
    try:
        from pypdf import PdfReader
        reader = PdfReader(path)
        pypdf_text = "\n".join(page.extract_text() or "" for page in reader.pages)
        if _has_usable_text(pypdf_text):
            return pypdf_text
    except Exception:
        # Try pdfplumber below; it can handle some PDFs pypdf cannot.
        pass
    try:
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            pdfplumber_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        return pdfplumber_text if _has_usable_text(pdfplumber_text) else None
    except Exception:
        return None
