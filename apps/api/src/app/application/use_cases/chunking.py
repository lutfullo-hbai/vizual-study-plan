"""Deterministic paragraph-aware text chunking for RAG indexing."""

DEFAULT_MAX_CHARS = 800
DEFAULT_OVERLAP_CHARS = 100


def chunk_text(
    text: str,
    *,
    max_chars: int = DEFAULT_MAX_CHARS,
    overlap_chars: int = DEFAULT_OVERLAP_CHARS,
) -> list[str]:
    paragraphs = [paragraph.strip() for paragraph in text.split("\n\n") if paragraph.strip()]
    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        while len(paragraph) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            cut = paragraph.rfind(" ", 0, max_chars)
            if cut <= 0:
                cut = max_chars
            piece = paragraph[:cut].strip()
            chunks.append(piece)
            remainder = paragraph[cut:].strip()
            if remainder and overlap_chars:
                tail = piece[-overlap_chars:].strip()
                # back up to a word boundary so the overlap starts cleanly
                tail = tail[tail.find(" ") + 1 :] if " " in tail else tail
                paragraph = f"{tail} {remainder}".strip()
            else:
                paragraph = remainder
        if not current:
            current = paragraph
        elif len(current) + 2 + len(paragraph) <= max_chars:
            current = f"{current}\n\n{paragraph}"
        else:
            chunks.append(current)
            overlap = current[-overlap_chars:].strip() if overlap_chars else ""
            current = f"{overlap}\n\n{paragraph}".strip() if overlap else paragraph
    if current:
        chunks.append(current)
    return [chunk for chunk in chunks if chunk]
