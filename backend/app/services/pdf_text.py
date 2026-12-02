import io
import re

from pypdf import PdfReader

CHUNK_SIZE = 1400
CHUNK_OVERLAP = 200


def extract_chunks(data: bytes) -> tuple[int, list[tuple[int, int, str]]]:
    try:
        reader = PdfReader(io.BytesIO(data))
    except Exception as exc:
        raise ValueError("That PDF could not be read.") from exc
    if reader.is_encrypted:
        try:
            reader.decrypt("")
        except Exception as exc:
            raise ValueError("This PDF is password protected.") from exc
    chunks: list[tuple[int, int, str]] = []
    index = 0
    for page_number, page in enumerate(reader.pages, start=1):
        try:
            raw = page.extract_text() or ""
        except Exception:
            raw = ""
        for piece in _split(raw):
            chunks.append((page_number, index, piece))
            index += 1
    if not chunks:
        raise ValueError(
            "This PDF has no selectable text. Upload a textbook file whose text can be selected, not a scan of photos."
        )
    return len(reader.pages), chunks


def _split(raw: str) -> list[str]:
    text = raw.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) < 80:
        return []
    if len(text) <= CHUNK_SIZE:
        return [text]
    pieces: list[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + CHUNK_SIZE)
        piece = text[start:end].strip()
        if len(piece) >= 80:
            pieces.append(piece)
        if end == len(text):
            break
        start = max(end - CHUNK_OVERLAP, start + 1)
    return pieces
