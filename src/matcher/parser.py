"""Extract plain text from PDF, DOCX, or TXT uploads. No disk writes."""

from __future__ import annotations

import io
import re
from typing import BinaryIO

MAX_CHARS = 50_000
MAX_UPLOAD_BYTES = 2 * 1024 * 1024  # 2 MB
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".text"}

_WS = re.compile(r"[ \t]+")
_BLANK = re.compile(r"\n{3,}")


def _normalize(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _WS.sub(" ", text)
    text = _BLANK.sub("\n\n", text)
    return text.strip()


def extract_text_from_pdf(data: bytes) -> str:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    parts: list[str] = []
    for page in reader.pages:
        parts.append(page.extract_text() or "")
    return _normalize("\n".join(parts))


def extract_text_from_docx(data: bytes) -> str:
    from docx import Document

    doc = Document(io.BytesIO(data))
    return _normalize("\n".join(p.text for p in doc.paragraphs if p.text))


def extract_text_from_plain(data: bytes) -> str:
    for encoding in ("utf-8", "latin-1", "cp1252"):
        try:
            return _normalize(data.decode(encoding))
        except UnicodeDecodeError:
            continue
    return _normalize(data.decode("utf-8", errors="replace"))


def extract_text(file_obj: BinaryIO | bytes, filename: str) -> str:
    """Return normalized text from an in-memory file. Raises ValueError on bad input."""
    name = (filename or "").lower().strip()
    ext = ""
    if "." in name:
        ext = "." + name.rsplit(".", 1)[-1]

    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext or name}'. Use PDF, DOCX, or TXT."
        )

    data = file_obj if isinstance(file_obj, bytes) else file_obj.read()
    if not data:
        raise ValueError("The file is empty.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise ValueError("File is larger than 2 MB. Please upload a smaller file.")

    if ext == ".pdf":
        text = extract_text_from_pdf(data)
    elif ext == ".docx":
        text = extract_text_from_docx(data)
    else:
        text = extract_text_from_plain(data)

    if not text:
        raise ValueError("Could not extract any text from the file.")
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS]
    return text


def validate_text(text: str, label: str = "text") -> str:
    """Validate pasted text. Returns normalized string or raises ValueError."""
    if text is None:
        raise ValueError(f"{label} is missing.")
    cleaned = _normalize(str(text))
    if not cleaned:
        raise ValueError(f"{label} is empty. Paste some content or use a sample.")
    if len(cleaned) < 40:
        raise ValueError(f"{label} is too short to analyze (need at least ~40 characters).")
    if len(cleaned) > MAX_CHARS:
        cleaned = cleaned[:MAX_CHARS]
    return cleaned
