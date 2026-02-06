
def chunk_text(text: str, max_words: int = 180, overlap_words: int = 30) -> list[str]:
    words = text.split()
    if not words:
        return []

    chunks: list[str] = []
    step = max(1, max_words - overlap_words)
    for start in range(0, len(words), step):
        piece = words[start : start + max_words]
        if not piece:
            break
        chunks.append(" ".join(piece))
        if start + max_words >= len(words):
            break
    return chunks
