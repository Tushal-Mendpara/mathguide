import json
import random
import re
import threading
import time

from app.config import llm_settings
from app.database import connect, utcnow
from app.services.book_index import assign_chapters
from app.services.llm import TutorUnavailable, configured, generate
from app.services.retrieval import content_tokens
from app.services.textbooks import get_textbook

def reset_stuck_builds() -> None:
    conn = connect()
    try:
        columns = {row[1] for row in conn.execute("PRAGMA table_info(textbooks)")}
        if "question_status" not in columns:
            return
        conn.execute(
            "UPDATE textbooks SET question_status = 'empty' WHERE question_status = 'building'"
        )
        conn.commit()
    finally:
        conn.close()
_LOCKS: dict[int, threading.Lock] = {}
_GUARD = threading.Lock()


def _lock_for(textbook_id: int) -> threading.Lock:
    with _GUARD:
        lock = _LOCKS.get(textbook_id)
        if lock is None:
            lock = threading.Lock()
            _LOCKS[textbook_id] = lock
        return lock


def bank_status(conn, class_row) -> dict:
    book = get_textbook(conn, class_row["board"], int(class_row["standard"]))
    if book is None:
        return {"has_textbook": False, "status": "none", "count": 0, "error": ""}
    count = conn.execute(
        "SELECT COUNT(*) AS n FROM textbook_questions WHERE textbook_id = ?",
        (book["id"],),
    ).fetchone()["n"]
    return {
        "has_textbook": True,
        "status": book["question_status"] or "empty",
        "count": count,
        "error": book["question_error"] or "",
        "built_at": book["question_built_at"],
    }


def list_bank(conn, class_row, chapter_id: int | None) -> list[dict] | None:
    book = get_textbook(conn, class_row["board"], int(class_row["standard"]))
    if book is None:
        return None
    count = conn.execute(
        "SELECT COUNT(*) AS n FROM textbook_questions WHERE textbook_id = ?",
        (book["id"],),
    ).fetchone()["n"]
    if count == 0:
        return None
    if chapter_id is None:
        rows = conn.execute(
            """
            SELECT id, chapter_id, chapter_number, chapter_title, qtype, prompt
            FROM textbook_questions
            WHERE textbook_id = ?
            ORDER BY chapter_number, id
            """,
            (book["id"],),
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT id, chapter_id, chapter_number, chapter_title, qtype, prompt
            FROM textbook_questions
            WHERE textbook_id = ? AND chapter_id = ?
            ORDER BY id
            """,
            (book["id"], chapter_id),
        ).fetchall()
    return [
        {
            "id": row["id"],
            "chapter_id": row["chapter_id"],
            "chapter_number": row["chapter_number"],
            "chapter_title": row["chapter_title"],
            "qtype": row["qtype"],
            "pattern": row["prompt"],
            "source": "textbook",
        }
        for row in rows
    ]


def sample_questions(conn, class_row, chapter_id: int | None, count: int) -> list[dict]:
    book = get_textbook(conn, class_row["board"], int(class_row["standard"]))
    if book is None:
        return []
    if chapter_id is None:
        rows = conn.execute(
            "SELECT * FROM textbook_questions WHERE textbook_id = ?",
            (book["id"],),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM textbook_questions WHERE textbook_id = ? AND chapter_id = ?",
            (book["id"], chapter_id),
        ).fetchall()
    if not rows:
        return []
    picked = random.sample(list(rows), k=min(count, len(rows)))
    items = []
    for row in picked:
        options = json.loads(row["options_json"]) if row["options_json"] else None
        items.append(
            {
                "template_id": None,
                "qtype": "mcq" if options else row["qtype"],
                "prompt": row["prompt"],
                "options": options,
                "correct_answer": row["correct_answer"],
                "solution_text": row["solution_text"],
            }
        )
    return items


_QUEUE: list[int] = []
_QUEUE_LOCK = threading.Lock()
_ACTIVE: int | None = None
_WORKER: threading.Thread | None = None


def start_build(textbook_id: int) -> str:
    """Queue a gap-fill. Only one textbook is read at a time, so the model is not flooded."""
    conn = connect()
    try:
        row = conn.execute("SELECT id FROM textbooks WHERE id = ?", (textbook_id,)).fetchone()
        if row is None:
            return "missing"
        conn.execute(
            "UPDATE textbooks SET question_status = 'building', question_error = NULL WHERE id = ?",
            (textbook_id,),
        )
        conn.commit()
    finally:
        conn.close()
    with _QUEUE_LOCK:
        global _WORKER
        if textbook_id != _ACTIVE and textbook_id not in _QUEUE:
            _QUEUE.append(textbook_id)
        if _WORKER is None or not _WORKER.is_alive():
            _WORKER = threading.Thread(target=_drain, daemon=True)
            _WORKER.start()
    return "building"


def _drain() -> None:
    global _ACTIVE
    while True:
        with _QUEUE_LOCK:
            if not _QUEUE:
                _ACTIVE = None
                return
            textbook_id = _QUEUE.pop(0)
            _ACTIVE = textbook_id
        _build_safe(textbook_id)


def _build_safe(textbook_id: int) -> None:
    lock = _lock_for(textbook_id)
    with lock:
        try:
            _build(textbook_id)
        except Exception as exc:
            _mark(textbook_id, "failed", str(exc)[:240])


def _mark(textbook_id: int, status: str, error: str | None) -> None:
    conn = connect()
    try:
        conn.execute(
            """
            UPDATE textbooks
            SET question_status = ?, question_error = ?, question_built_at = ?
            WHERE id = ?
            """,
            (status, error, utcnow() if status == "ready" else None, textbook_id),
        )
        conn.commit()
    finally:
        conn.close()


def _build(textbook_id: int) -> None:
    if not configured():
        _mark(textbook_id, "failed", "Add the AI key on the admin desk before building the question bank.")
        return
    conn = connect()
    try:
        book = conn.execute("SELECT * FROM textbooks WHERE id = ?", (textbook_id,)).fetchone()
        if book is None:
            return
        already = conn.execute(
            "SELECT COUNT(*) AS n FROM textbook_questions WHERE textbook_id = ?",
            (textbook_id,),
        ).fetchone()["n"]
        have = {
            row["chapter_id"]
            for row in conn.execute(
                """
                SELECT DISTINCT chapter_id FROM textbook_questions
                WHERE textbook_id = ? AND chapter_id IS NOT NULL
                """,
                (textbook_id,),
            )
        }
        chapters = conn.execute(
            """
            SELECT id, chapter_number, title
            FROM chapters
            WHERE board = ? AND standard = ?
            ORDER BY chapter_number
            """,
            (book["board"], book["standard"]),
        ).fetchall()
        chunks = conn.execute(
            """
            SELECT page_number, text FROM textbook_chunks
            WHERE textbook_id = ?
            ORDER BY chunk_index
            """,
            (textbook_id,),
        ).fetchall()
        total = 0
        skipped: list[str] = []
        for chapter in chapters:
            if chapter["id"] in have:
                continue
            batches = _passages(chunks, chapter["title"], int(chapter["chapter_number"]), chapters)
            for batch in batches:
                try:
                    found = _extract(book["board"], int(book["standard"]), chapter["title"], batch)
                except TutorUnavailable as exc:
                    skipped.append(chapter["title"])
                    print(f"Question bank skipped {chapter['title']}: {exc.detail}", flush=True)
                    break
                for item in found:
                    conn.execute(
                        """
                        INSERT INTO textbook_questions (
                          textbook_id, chapter_id, chapter_number, chapter_title, qtype,
                          prompt, options_json, correct_answer, solution_text, source_page, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            textbook_id,
                            chapter["id"],
                            chapter["chapter_number"],
                            chapter["title"],
                            item["qtype"],
                            item["prompt"],
                            json.dumps(item["options"]) if item["options"] else None,
                            item["answer"],
                            item["solution"],
                            item["page"],
                            utcnow(),
                        ),
                    )
                    total += 1
                conn.commit()
            print(f"Question bank: {book['board']} {book['standard']} chapter {chapter['chapter_number']} done.", flush=True)
        if total == 0 and already == 0:
            detail = "No exercise questions could be read from this textbook."
            if skipped:
                detail = "The AI model was busy before any questions could be saved. Wait a minute and try again."
            _mark(textbook_id, "failed", detail)
            return
        note = None
        if skipped:
            note = "Some chapters were skipped because the model was busy. Use Try again on the Practice page to fill them in."
        _mark(textbook_id, "ready", note)
        print(f"Question bank ready: {total} questions.", flush=True)
    finally:
        conn.close()


def _passages(chunks, title: str, number: int, chapters) -> list[str]:
    pages = assign_chapters(chunks, chapters)
    owned = [row for row in chunks if pages.get(row["page_number"]) == number]
    if len(owned) >= 4:
        exercise = [row for row in owned if re.search(r"\bexercise\b", row["text"], re.I)]
        pool = exercise if len(exercise) >= 2 else owned
        ordered = [(row["page_number"], row["text"]) for row in pool[:18]]
        return _batches(ordered)

    wanted = set(content_tokens(title))
    number_mark = str(number)
    scored = []
    for row in chunks:
        text = row["text"]
        tokens = set(content_tokens(text))
        score = len(wanted & tokens) * 2
        lowered = text.lower()
        marked = (
            f"chapter {number_mark}" in lowered
            or f"exercise {number_mark}." in lowered
            or f"exercise {number_mark} " in lowered
        )
        if marked:
            score += 4
        if score <= 0 or not (marked or (wanted & tokens)):
            continue
        scored.append((score, row["page_number"], text))
    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    exercise = [item for item in scored if "exercise" in item[2].lower()]
    chosen = exercise or scored
    return _batches([(page, text) for _score, page, text in chosen[:16]])


def _batches(pieces: list[tuple[int, str]]) -> list[str]:
    batches: list[str] = []
    current: list[str] = []
    size = 0
    for page, text in pieces:
        piece = f"[Page {page}]\n{text.strip()}"
        if size + len(piece) > 7000 and current:
            batches.append("\n\n".join(current))
            current = []
            size = 0
            if len(batches) == 2:
                break
        current.append(piece)
        size += len(piece)
    if current and len(batches) < 2:
        batches.append("\n\n".join(current))
    return batches


def _extract(board: str, standard: int, title: str, passage: str) -> list[dict]:
    system = (
        "You extract maths practice questions from one school textbook chapter. "
        "Return only JSON, with no markdown. "
        "Use questions that are printed in the passage: exercises first, then solved examples if exercises are scarce. "
        "Skip a question that cannot be answered without a missing figure. "
        "Solve each question. The answer must be short: a number, a fraction, an expression, or one option. "
        'Schema: {"questions":[{"qtype":"mcq"|"numeric"|"short","prompt":"...","options":["..."] or null,'
        '"answer":"...","solution":"two or three short steps","page":1}]} '
        "At most 8 questions. Each question must ask for one answer, not a list of parts. "
        "options is required for mcq and must include the answer exactly. "
        "If the passage has no usable question, return {\"questions\":[]}."
    )
    user = (
        f"{board} Standard {standard}, chapter: {title}\n\n"
        f"Textbook passage:\n{passage}"
    )
    settings = llm_settings()
    models = [settings["model"]]
    if settings["provider"] == "groq" and settings["model"] != "openai/gpt-oss-20b":
        models.append("openai/gpt-oss-20b")
    last_error = None
    for model in models:
        for attempt in range(2):
            try:
                raw = generate(system, user, timeout=70, model=model)
                return _clean(_parse(raw))
            except TutorUnavailable as exc:
                last_error = exc
                detail = exc.detail.lower()
                if "busy" not in detail and "too long" not in detail and "could not answer" not in detail:
                    raise
                time.sleep(3 * (attempt + 1))
    raise last_error


def _parse(raw: str) -> list[dict]:
    text = raw.strip()
    text = re.sub(r"^```(?:json)?", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return []
    try:
        data = json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return []
    questions = data.get("questions") if isinstance(data, dict) else None
    return questions if isinstance(questions, list) else []


def _clean(questions: list, limit: int = 8) -> list[dict]:
    cleaned = []
    seen: set[str] = set()
    for item in questions:
        if not isinstance(item, dict):
            continue
        prompt = str(item.get("prompt") or "").strip()
        answer = str(item.get("answer") or "").strip()
        if len(prompt) < 12 or not answer or len(answer) > 80:
            continue
        key = re.sub(r"\s+", " ", prompt.lower())
        if key in seen:
            continue
        seen.add(key)
        qtype = str(item.get("qtype") or "short").lower()
        if qtype not in {"mcq", "numeric", "short"}:
            qtype = "numeric" if re.search(r"\d", answer) else "short"
        options = item.get("options")
        if qtype == "mcq":
            if not isinstance(options, list):
                continue
            options = [str(option).strip() for option in options if str(option).strip()]
            if answer not in options:
                options.append(answer)
            if len(options) < 2:
                qtype = "short"
                options = None
        else:
            options = None
        solution = str(item.get("solution") or "").strip() or f"The answer is {answer}."
        page = item.get("page")
        try:
            page = int(page)
        except (TypeError, ValueError):
            page = None
        cleaned.append(
            {
                "qtype": qtype,
                "prompt": prompt,
                "options": options,
                "answer": answer,
                "solution": solution,
                "page": page,
            }
        )
        if len(cleaned) == limit:
            break
    return cleaned
