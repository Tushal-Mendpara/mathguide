from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.database import as_dict, get_db
from app.deps import current_user, require_class

router = APIRouter(prefix="/classes", tags=["classes"])


class ClassIn(BaseModel):
    board: str
    standard: int = Field(ge=6, le=10)


def _stats(db, user_id: int, class_row) -> dict:
    chapter_count = db.execute(
        "SELECT COUNT(*) AS n FROM chapters WHERE board = ? AND standard = ?",
        (class_row["board"], class_row["standard"]),
    ).fetchone()["n"]
    completed = db.execute(
        """
        SELECT COUNT(*) AS n FROM chapter_progress
        WHERE user_id = ? AND class_id = ? AND completed = 1
        """,
        (user_id, class_row["id"]),
    ).fetchone()["n"]
    bookmarks = db.execute(
        "SELECT COUNT(*) AS n FROM bookmarks WHERE user_id = ? AND class_id = ?",
        (user_id, class_row["id"]),
    ).fetchone()["n"]
    tests = db.execute(
        """
        SELECT score, total FROM tests
        WHERE user_id = ? AND class_id = ? AND submitted_at IS NOT NULL
        """,
        (user_id, class_row["id"]),
    ).fetchall()
    average = None
    if tests:
        average = round(sum((row["score"] / row["total"]) * 100 for row in tests if row["total"]) / len(tests))
    return {
        "chapters": chapter_count,
        "completed": completed,
        "bookmarks": bookmarks,
        "tests": len(tests),
        "average_score": average,
    }


def _chapters(db, user_id: int, class_row) -> list[dict]:
    rows = db.execute(
        """
        SELECT c.id, c.chapter_number, c.title, c.summary, c.topic,
               CASE WHEN p.completed = 1 THEN 1 ELSE 0 END AS completed,
               CASE WHEN b.id IS NULL THEN 0 ELSE 1 END AS bookmarked
        FROM chapters c
        LEFT JOIN chapter_progress p
          ON p.chapter_id = c.id AND p.user_id = ? AND p.class_id = ?
        LEFT JOIN bookmarks b
          ON b.chapter_id = c.id AND b.user_id = ? AND b.class_id = ?
        WHERE c.board = ? AND c.standard = ?
        ORDER BY c.chapter_number
        """,
        (user_id, class_row["id"], user_id, class_row["id"], class_row["board"], class_row["standard"]),
    ).fetchall()
    items = []
    for row in rows:
        item = as_dict(row)
        item["completed"] = bool(item["completed"])
        item["bookmarked"] = bool(item["bookmarked"])
        items.append(item)
    return items


def _recent_scores(db, user_id: int, class_id: int) -> list[dict]:
    rows = db.execute(
        """
        SELECT t.id, t.score, t.total, t.submitted_at, t.timed, t.chapter_id, c.title AS chapter_title
        FROM tests t
        LEFT JOIN chapters c ON c.id = t.chapter_id
        WHERE t.user_id = ? AND t.class_id = ? AND t.submitted_at IS NOT NULL
        ORDER BY t.submitted_at DESC
        LIMIT 5
        """,
        (user_id, class_id),
    ).fetchall()
    return [as_dict(row) for row in rows]


@router.get("")
def list_classes(user=Depends(current_user), db=Depends(get_db)):
    rows = db.execute(
        "SELECT * FROM classes WHERE user_id = ? ORDER BY created_at, id",
        (user["id"],),
    ).fetchall()
    payload = []
    for row in rows:
        item = as_dict(row)
        item["stats"] = _stats(db, user["id"], row)
        payload.append(item)
    return payload


@router.post("")
def create_class(body: ClassIn, user=Depends(current_user), db=Depends(get_db)):
    board = body.board.strip().upper()
    if board not in {"CBSE", "GSEB"}:
        raise HTTPException(status_code=400, detail="Choose CBSE or GSEB.")
    exists = db.execute(
        "SELECT id FROM classes WHERE user_id = ? AND board = ? AND standard = ?",
        (user["id"], board, body.standard),
    ).fetchone()
    if exists:
        raise HTTPException(status_code=409, detail="You already added this class.")
    known = db.execute(
        "SELECT COUNT(*) AS n FROM chapters WHERE board = ? AND standard = ?",
        (board, body.standard),
    ).fetchone()["n"]
    if known == 0:
        raise HTTPException(status_code=400, detail="That board and standard is not in the syllabus yet.")
    cur = db.execute(
        "INSERT INTO classes (user_id, board, standard) VALUES (?, ?, ?)",
        (user["id"], board, body.standard),
    )
    row = db.execute("SELECT * FROM classes WHERE id = ?", (cur.lastrowid,)).fetchone()
    item = as_dict(row)
    item["stats"] = _stats(db, user["id"], row)
    return item


@router.get("/{class_id}")
def get_class(class_id: int, user=Depends(current_user), db=Depends(get_db)):
    row = require_class(db, user["id"], class_id)
    chapters = _chapters(db, user["id"], row)
    continue_chapter = next((ch for ch in chapters if not ch["completed"]), chapters[0] if chapters else None)
    return {
        "class": as_dict(row),
        "stats": _stats(db, user["id"], row),
        "chapters": chapters,
        "continue_chapter": continue_chapter,
        "recent_scores": _recent_scores(db, user["id"], row["id"]),
    }


@router.delete("/{class_id}")
def delete_class(class_id: int, user=Depends(current_user), db=Depends(get_db)):
    require_class(db, user["id"], class_id)
    db.execute("DELETE FROM classes WHERE id = ? AND user_id = ?", (class_id, user["id"]))
    return {"ok": True}
