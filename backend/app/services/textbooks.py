from pathlib import Path

from app.config import TEXTBOOK_DIR
from app.database import utcnow
from app.services.book_index import assign_chapters, focus_chapter
from app.services.pdf_text import extract_chunks
from app.services.retrieval import content_tokens

GENERIC = {
    "solve", "calculate", "value", "formula", "number", "find", "answer",
    "example", "equation", "explain", "chapter", "class", "standard", "math",
    "maths", "question", "problem", "page", "what", "how", "why", "please",
    "tell", "give", "show", "define", "mean", "meaning", "note", "notes",
}


def stored_path(board: str, standard: int) -> Path:
    return TEXTBOOK_DIR / f"{board.lower()}-std{standard}.pdf"


def list_textbooks(conn) -> list[dict]:
    rows = conn.execute(
        """
        SELECT t.board, t.standard, t.original_name, t.page_count, t.uploaded_at,
               t.question_status,
               (SELECT COUNT(*) FROM textbook_chunks c WHERE c.textbook_id = t.id) AS chunk_count,
               (SELECT COUNT(*) FROM textbook_questions q WHERE q.textbook_id = t.id) AS question_count
        FROM textbooks t
        ORDER BY t.board, t.standard
        """
    ).fetchall()
    return [dict(row) for row in rows]


def get_textbook(conn, board: str, standard: int):
    return conn.execute(
        "SELECT * FROM textbooks WHERE board = ? AND standard = ?",
        (board, standard),
    ).fetchone()


def public_textbook(row) -> dict | None:
    if row is None:
        return None
    return {
        "available": True,
        "board": row["board"],
        "standard": row["standard"],
        "original_name": row["original_name"],
        "page_count": row["page_count"],
        "uploaded_at": row["uploaded_at"],
    }


def replace_textbook(conn, board: str, standard: int, original_name: str, data: bytes, user_id: int) -> dict:
    page_count, chunks = extract_chunks(data)
    path = stored_path(board, standard)
    existing = get_textbook(conn, board, standard)
    if existing is not None:
        conn.execute("DELETE FROM textbooks WHERE id = ?", (existing["id"],))
    cur = conn.execute(
        """
        INSERT INTO textbooks (
          board, standard, stored_name, original_name, page_count, uploaded_by, uploaded_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (board, standard, path.name, original_name[:180], page_count, user_id, utcnow()),
    )
    textbook_id = cur.lastrowid
    conn.executemany(
        """
        INSERT INTO textbook_chunks (textbook_id, page_number, chunk_index, text)
        VALUES (?, ?, ?, ?)
        """,
        [(textbook_id, page, index, text) for page, index, text in chunks],
    )
    path.write_bytes(data)
    saved = get_textbook(conn, board, standard)
    info = public_textbook(saved)
    info["id"] = saved["id"]
    info["chunk_count"] = len(chunks)
    return info


def delete_textbook(conn, board: str, standard: int) -> bool:
    row = get_textbook(conn, board, standard)
    if row is None:
        return False
    conn.execute("DELETE FROM textbooks WHERE id = ?", (row["id"],))
    stored_path(board, standard).unlink(missing_ok=True)
    return True


def search_chunks(conn, textbook_id: int, query: str, limit: int = 4) -> list[dict]:
    from app.services.retrieval import score_documents

    rows = conn.execute(
        """
        SELECT page_number, chunk_index, text
        FROM textbook_chunks
        WHERE textbook_id = ?
        ORDER BY chunk_index
        """,
        (textbook_id,),
    ).fetchall()
    if not rows:
        return []
    book = conn.execute(
        "SELECT board, standard FROM textbooks WHERE id = ?",
        (textbook_id,),
    ).fetchone()
    chapters = []
    if book is not None:
        chapters = conn.execute(
            """
            SELECT chapter_number, title, topic
            FROM chapters
            WHERE board = ? AND standard = ?
            ORDER BY chapter_number
            """,
            (book["board"], book["standard"]),
        ).fetchall()
    focus = focus_chapter(query, chapters)
    pages = assign_chapters(rows)
    documents = [row["text"] for row in rows]
    scores = score_documents(query, documents)
    if focus is not None:
        for index, row in enumerate(rows):
            chapter = pages.get(row["page_number"])
            if chapter == focus:
                scores[index] += 8
            elif chapter is not None:
                scores[index] *= 0.2
    wanted = set(content_tokens(query)) - GENERIC
    if not wanted:
        return []
    needed = 1 if len(wanted) == 1 else 2
    ranked = sorted(range(len(rows)), key=lambda i: scores[i], reverse=True)
    hits = []
    focused_hits = []
    for index in ranked:
        if scores[index] <= 0:
            break
        text = rows[index]["text"]
        overlap = len(wanted & set(content_tokens(text)))
        in_focus = focus is not None and pages.get(rows[index]["page_number"]) == focus
        if overlap < needed and not in_focus:
            continue
        if in_focus and overlap < 1:
            continue
        hit = {
            "page_number": rows[index]["page_number"],
            "chunk_index": rows[index]["chunk_index"],
            "text": text,
            "score": scores[index],
        }
        if in_focus:
            focused_hits.append(hit)
        else:
            hits.append(hit)
    chosen = focused_hits if focused_hits else hits
    return chosen[:limit]
