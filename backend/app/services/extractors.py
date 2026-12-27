"""Module 2 (part): file validation + text extraction for uploads."""

import io

from app.core.config import (
    LANGUAGE_EXTENSIONS,
    MAX_UPLOAD_BYTES,
    TEXT_EXTENSIONS,
)

EXT_TO_LANGUAGE = {
    ext: language
    for language, exts in LANGUAGE_EXTENSIONS.items()
    for ext in exts
}

MAX_PDF_PAGES = 100
MAX_CHARS = 100_000


def classify_extension(ext: str) -> tuple[str | None, str | None]:
    """Return (kind, language). kind is 'text', 'code', or (None, None)."""
    ext = ext.lower()
    if ext in TEXT_EXTENSIONS:
        return "text", None
    if ext in EXT_TO_LANGUAGE:
        return "code", EXT_TO_LANGUAGE[ext]
    return None, None


def validate_upload(filename: str, size_bytes: int) -> tuple[str, str | None]:
    if not filename or "." not in filename:
        raise ValueError("File must have an extension")
    ext = "." + filename.rsplit(".", 1)[-1].lower()
    kind, language = classify_extension(ext)
    if kind is None:
        raise ValueError(f"Unsupported file type '{ext}'")
    if size_bytes <= 0:
        raise ValueError("Uploaded file is empty")
    if size_bytes > MAX_UPLOAD_BYTES:
        raise ValueError(
            f"File too large ({size_bytes} bytes). Limit is {MAX_UPLOAD_BYTES} bytes."
        )
    return kind, language


def extract_text(data: bytes, ext: str) -> str:
    ext = ext.lower()
    if ext in (".txt", ".md"):
        text = data.decode("utf-8", errors="replace")
    elif ext == ".pdf":
        text = _extract_pdf(data)
    elif ext == ".docx":
        text = _extract_docx(data)
    else:  # source-code file: treat as plain text
        text = data.decode("utf-8", errors="replace")
    text = text.strip()
    if not text:
        raise ValueError("No readable text found in the uploaded file")
    if len(text) > MAX_CHARS:
        raise ValueError(
            f"Extracted content too large ({len(text)} chars). Limit is {MAX_CHARS}."
        )
    return text


def _extract_pdf(data: bytes) -> str:
    import fitz  # PyMuPDF

    with fitz.open(stream=data, filetype="pdf") as doc:
        if len(doc) > MAX_PDF_PAGES:
            raise ValueError(
                f"PDF has {len(doc)} pages. Limit is {MAX_PDF_PAGES} pages."
            )
        return "\n\n".join(page.get_text() for page in doc)


def _extract_docx(data: bytes) -> str:
    from docx import Document

    doc = Document(io.BytesIO(data))
    lines = [p.text for p in doc.paragraphs if p.text]
    for table in doc.tables:
        for row in table.rows:
            row_cells = [c.text.strip() for c in row.cells if c.text.strip()]
            if row_cells:
                lines.append(" | ".join(row_cells))
    return "\n\n".join(lines)
