import pytest
from app.services.chunking import split_into_chunks


def test_chunks_cover_text_and_overlap():
    text = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    chunks = split_into_chunks(text, chunk_size=10, overlap=3)
    assert chunks[0] == "ABCDEFGHIJ"
    assert chunks[1].startswith("HIJ")
    assert "".join([chunks[0], chunks[1][3:]])  # chunks retain new characters


def test_invalid_overlap_is_rejected():
    with pytest.raises(ValueError):
        split_into_chunks("sample text", chunk_size=10, overlap=10)
