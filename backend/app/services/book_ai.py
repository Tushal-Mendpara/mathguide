"""Write chapter notes and practice questions from textbook theory."""

import re

from app.database import utcnow
from app.services.book_index import assign_chapters
from app.services.llm import TutorUnavailable, generate
from app.services.question_bank import _clean, _parse
from app.services.textbooks import get_textbook

EXERCISE = re.compile(r"^\s*(exercise|ex\.)\b", re.I)


def theory_text(conn, book, chapter_numbers: list[int], max_chars: int = 6500) -> str:
    chunks = conn.execute(
        """
        SELECT page_number, text FROM textbook_chunks
        WHERE textbook_id = ? ORDER BY chunk_index
        """,
        (book["id"],),
    ).fetchall()
    chapters = conn.execute(
        """
        SELECT chapter_number, title, topic FROM chapters
        WHERE board = ? AND standard = ? ORDER BY chapter_number
        """,
        (book["board"], book["standard"]),
    ).fetchall()
    pages = assign_chapters(chunks, chapters)
    wanted = set(chapter_numbers)
    owned = [row for row in chunks if pages.get(row["page_number"]) in wanted]
    theory = [row for row in owned if not EXERCISE.match(row["text"] or "")]
    pool = theory if sum(len(row["text"]) for row in theory) >= 400 else owned
    parts = []
    size = 0
    per_chapter = max_chars // max(1, len(wanted))
    used = {number: 0 for number in wanted}
    for row in pool:
        number = pages.get(row["page_number"])
        if used.get(number, 0) >= per_chapter:
            continue
        piece = f"[Page {row['page_number']}]\n{row['text'].strip()}"
        if size + len(piece) > max_chars:
            break
        parts.append(piece)
        size += len(piece)
        used[number] = used.get(number, 0) + len(piece)
    return "\n\n".join(parts)


def _chapter_numbers(conn, class_row, chapter_id: int | None) -> tuple[list[int], str]:
    if chapter_id is not None:
        row = conn.execute(
            "SELECT chapter_number, title FROM chapters WHERE id = ?",
            (chapter_id,),
        ).fetchone()
        return [int(row["chapter_number"])], row["title"]
    rows = conn.execute(
        """
        SELECT chapter_number, title FROM chapters
        WHERE board = ? AND standard = ? ORDER BY chapter_number
        """,
        (class_row["board"], class_row["standard"]),
    ).fetchall()
    picked = rows[:4]
    title = ", ".join(row["title"] for row in picked)
    return [int(row["chapter_number"]) for row in picked], title


def generate_practice(conn, class_row, chapter_id: int | None, count: int) -> list[dict]:
    book = get_textbook(conn, class_row["board"], int(class_row["standard"]))
    if book is None:
        return []
    numbers, title = _chapter_numbers(conn, class_row, chapter_id)
    passages = theory_text(conn, book, numbers)
    if not passages:
        raise TutorUnavailable(
            "This chapter could not be found in the textbook. Try another chapter."
        )
    system = (
        "You write new school maths practice questions from textbook theory. "
        "Use only the ideas in the passages. Do not copy a printed exercise word for word. "
        "Return one JSON object and nothing else: "
        '{"questions":[{"qtype":"numeric","prompt":"...","answer":"...","solution":"..."}]} '
        "qtype is numeric, short, or mcq. For mcq include options as a list of short strings and put the correct one in answer. "
        "Each answer must be short enough to type: a number, a fraction, or a short expression. "
        "solution is one or two sentences of working."
    )
    user = (
        f"Chapter: {title}\n"
        f"Write exactly {count} new questions.\n\n"
        f"Textbook theory:\n{passages}"
    )
    raw = generate(system, user, timeout=70)
    cleaned = _clean(_parse(raw), limit=count)
    if not cleaned:
        raise TutorUnavailable("The model did not return usable questions. Try again in a moment.")
    return [
        {
            "template_id": None,
            "prompt": item["prompt"],
            "options": item["options"],
            "correct_answer": item["answer"],
            "solution_text": item["solution"],
        }
        for item in cleaned
    ]


def chapter_notes(conn, class_row, chapter) -> tuple[str, bool]:
    """Notes grounded in the textbook. Falls back to the short built-in notes."""
    book = get_textbook(conn, class_row["board"], int(class_row["standard"]))
    original = chapter["content_md"]
    if book is None:
        return original, False
    cached = conn.execute(
        """
        SELECT content_md FROM chapter_book_notes
        WHERE chapter_id = ? AND textbook_id = ?
        """,
        (chapter["id"], book["id"]),
    ).fetchone()
    if cached:
        return cached["content_md"], True
    passages = theory_text(conn, book, [int(chapter["chapter_number"])], max_chars=7000)
    if not passages:
        return original, False
    system = (
        f"You write study notes for {class_row['board']} Standard {class_row['standard']}. "
        "Use only the textbook passages. Do not copy long quotations. "
        "Write markdown with these headings: Idea, Key points, Formulas, A short example. "
        "Keep it under 400 words. End with a line that lists the page numbers you used."
    )
    user = f"Chapter {chapter['chapter_number']}: {chapter['title']}\n\n{passages}"
    try:
        text = generate(system, user, timeout=70).strip()
    except TutorUnavailable:
        return original, False
    if len(text) < 80:
        return original, False
    conn.execute(
        """
        INSERT INTO chapter_book_notes (chapter_id, textbook_id, content_md, created_at)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(chapter_id, textbook_id) DO UPDATE SET
          content_md = excluded.content_md,
          created_at = excluded.created_at
        """,
        (chapter["id"], book["id"], text, utcnow()),
    )
    return text, True
