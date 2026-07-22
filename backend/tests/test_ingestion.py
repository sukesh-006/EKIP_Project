"""
Unit tests for the ingestion service's text extraction / chunking logic —
pure functions, no external services needed.
"""
import pytest

from app.services import ingestion


def test_extract_file_type_supported():
    assert ingestion.extract_file_type("policy.PDF") == "pdf"
    assert ingestion.extract_file_type("notes.docx") == "docx"


def test_extract_file_type_unsupported_raises():
    with pytest.raises(ValueError):
        ingestion.extract_file_type("archive.zip")


def test_chunk_text_respects_size_bound():
    text = "\n".join([f"Paragraph number {i} with some filler content." for i in range(50)])
    chunks = ingestion.chunk_text(text, chunk_size=200, overlap=20)
    assert len(chunks) > 1
    # allow overlap slack over the nominal bound
    assert all(len(c) <= 260 for c in chunks)


def test_chunk_text_empty_input():
    assert ingestion.chunk_text("") == []


def test_chunk_text_single_short_paragraph():
    chunks = ingestion.chunk_text("Just one short line.", chunk_size=200, overlap=20)
    assert chunks == ["Just one short line."]
