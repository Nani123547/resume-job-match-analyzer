import io
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from matcher.parser import extract_text, validate_text, MAX_UPLOAD_BYTES


def test_validate_text_ok():
    text = "A" * 50
    assert validate_text(text, "resume") == text


def test_validate_text_empty():
    with pytest.raises(ValueError, match="empty"):
        validate_text("   ", "resume")


def test_validate_text_short():
    with pytest.raises(ValueError, match="too short"):
        validate_text("hello world", "job")


def test_extract_txt():
    data = b"Software engineer with Python and FastAPI experience over five years."
    out = extract_text(io.BytesIO(data), "resume.txt")
    assert "Python" in out


def test_extract_rejects_bad_ext():
    with pytest.raises(ValueError, match="Unsupported"):
        extract_text(io.BytesIO(b"abc"), "photo.png")


def test_extract_rejects_empty_file():
    with pytest.raises(ValueError, match="empty"):
        extract_text(io.BytesIO(b""), "x.txt")


def test_extract_rejects_huge_file():
    big = b"x" * (MAX_UPLOAD_BYTES + 1)
    with pytest.raises(ValueError, match="2 MB"):
        extract_text(io.BytesIO(big), "big.txt")


def test_extract_docx_roundtrip():
    pytest.importorskip("docx")
    from docx import Document

    buf = io.BytesIO()
    doc = Document()
    doc.add_paragraph("Built REST APIs with FastAPI and Docker on AWS.")
    doc.save(buf)
    text = extract_text(buf.getvalue(), "cv.docx")
    assert "FastAPI" in text
