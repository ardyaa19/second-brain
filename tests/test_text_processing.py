import pytest

from brain.text_processing import chunk_text, normalize_text


def test_normalize_text():
    text = "Hello    world\r\n\r\n\r\nThis is a test."

    result = normalize_text(text)

    assert result == "Hello world\n\nThis is a test."

from brain.text_processing import chunk_text


def test_chunk_text():
    text = "a" * 2500

    chunks = chunk_text(
        text,
        chunk_size=1000,
        overlap=200,
    )

    assert len(chunks) == 3
    assert len(chunks[0]) == 1000
    assert len(chunks[1]) == 1000
    assert len(chunks[2]) == 900

def test_chunks_overlap():
    text = "abcdefghijklmnopqrstuvwxyz"

    chunks = chunk_text(
        text,
        chunk_size=10,
        overlap=3,
    )

    assert chunks[0][-3:] == chunks[1][:3]

import pytest

from brain.text_processing import chunk_text


def test_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_text("hello", chunk_size=100, overlap=100)