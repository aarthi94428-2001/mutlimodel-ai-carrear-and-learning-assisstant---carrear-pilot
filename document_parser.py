"""Extract text from study material PDFs."""

from src.resume_parser import extract_text_from_pdf


def extract_pdf_text(file_bytes: bytes) -> str:
    return extract_text_from_pdf(file_bytes)
