from app.services.chunking import chunk_text
from app.services.search_service import cosine_similarity


def test_chunk_text_splits_long_text():
    text = " ".join(f"w{i}" for i in range(500))
    chunks = chunk_text(text, max_words=100, overlap_words=20)
    assert len(chunks) > 1
    assert all(len(chunk.split()) <= 100 for chunk in chunks)


def test_cosine_similarity_identity():
    v = [0.2, -0.4, 0.7]
    assert abs(cosine_similarity(v, v) - 0.69) < 1e-9


def test_cosine_similarity_mismatch_length():
    assert cosine_similarity([1.0], [1.0, 2.0]) == 0.0
