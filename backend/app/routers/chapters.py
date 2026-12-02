import json
import re

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

from app.config import MAX_PDF_BYTES, UPLOAD_DIR
from app.database import as_dict, get_db, utcnow
from app.deps import current_user, require_chapter, require_class
from app.services.book_ai import chapter_notes

router = APIRouter(prefix="/classes/{class_id}/chapters", tags=["chapters"])


class BookmarkIn(BaseModel):
    note: str = Field(default="", max_length=500)


class ProgressIn(BaseModel):
    completed: bool


def _slug(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug or "chapter"


def _formulas(raw: str) -> list:
    try:
        return json.loads(raw or "[]")
    except json.JSONDecodeError:
        return []


@router.get("")
def list_chapters(class_id: int, user=Depends(current_user), db=Depends(get_db)):
    class_row = require_class(db, user["id"], class_id)
    rows = db.execute(
        """
        SELECT c.id, c.chapter_number, c.title, c.summary, c.topic,
               CASE WHEN c.pdf_path IS NULL OR c.pdf_path = '' THEN 0 ELSE 1 END AS has_pdf,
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
        (user["id"], class_id, user["id"], class_id, class_row["board"], class_row["standard"]),
    ).fetchall()
    items = []
    for row in rows:
        item = as_dict(row)
        item["has_pdf"] = bool(item["has_pdf"])
        item["completed"] = bool(item["completed"])
        item["bookmarked"] = bool(item["bookmarked"])
        items.append(item)
    return items


@router.get("/{chapter_id}")
def get_chapter(class_id: int, chapter_id: int, user=Depends(current_user), db=Depends(get_db)):
    class_row = require_class(db, user["id"], class_id)
    chapter = require_chapter(db, class_row, chapter_id)
    bookmark = db.execute(
        """
        SELECT note, created_at FROM bookmarks
        WHERE user_id = ? AND class_id = ? AND chapter_id = ?
        """,
        (user["id"], class_id, chapter_id),
    ).fetchone()
    progress = db.execute(
        """
        SELECT completed FROM chapter_progress
        WHERE user_id = ? AND class_id = ? AND chapter_id = ?
        """,
        (user["id"], class_id, chapter_id),
    ).fetchone()
    notes, from_book = chapter_notes(db, class_row, chapter)
    data = as_dict(chapter)
    data["content_md"] = notes
    data["from_textbook"] = from_book
    data["formulas"] = _formulas(data.pop("formulas_json"))
    data["has_pdf"] = bool(data.get("pdf_path"))
    data.pop("pdf_path", None)
    data["bookmark"] = as_dict(bookmark)
    data["completed"] = bool(progress and progress["completed"])
    return data


@router.post("/{chapter_id}/bookmark")
def save_bookmark(
    class_id: int,
    chapter_id: int,
    body: BookmarkIn,
    user=Depends(current_user),
    db=Depends(get_db),
):
    class_row = require_class(db, user["id"], class_id)
    require_chapter(db, class_row, chapter_id)
    db.execute(
        """
        INSERT INTO bookmarks (user_id, class_id, chapter_id, note)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id, class_id, chapter_id)
        DO UPDATE SET note = excluded.note
        """,
        (user["id"], class_id, chapter_id, body.note.strip()),
    )
    return {"ok": True, "note": body.note.strip()}


@router.delete("/{chapter_id}/bookmark")
def delete_bookmark(class_id: int, chapter_id: int, user=Depends(current_user), db=Depends(get_db)):
    class_row = require_class(db, user["id"], class_id)
    require_chapter(db, class_row, chapter_id)
    db.execute(
        "DELETE FROM bookmarks WHERE user_id = ? AND class_id = ? AND chapter_id = ?",
        (user["id"], class_id, chapter_id),
    )
    return {"ok": True}


@router.post("/{chapter_id}/progress")
def save_progress(
    class_id: int,
    chapter_id: int,
    body: ProgressIn,
    user=Depends(current_user),
    db=Depends(get_db),
):
    class_row = require_class(db, user["id"], class_id)
    require_chapter(db, class_row, chapter_id)
    db.execute(
        """
        INSERT INTO chapter_progress (user_id, class_id, chapter_id, completed, updated_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(user_id, class_id, chapter_id)
        DO UPDATE SET completed = excluded.completed, updated_at = excluded.updated_at
        """,
        (user["id"], class_id, chapter_id, 1 if body.completed else 0, utcnow()),
    )
    return {"ok": True, "completed": body.completed}


@router.get("/{chapter_id}/notes")
def download_notes(class_id: int, chapter_id: int, user=Depends(current_user), db=Depends(get_db)):
    class_row = require_class(db, user["id"], class_id)
    chapter = require_chapter(db, class_row, chapter_id)
    notes, _from_book = chapter_notes(db, class_row, chapter)
    formulas = _formulas(chapter["formulas_json"])
    lines = [
        notes.rstrip(),
        "",
        "## Formula card",
        "",
    ]
    for item in formulas:
        lines.append(f"- **{item['name']}:** {item['expr']}")
    lines.append("")
    lines.append(f"_{class_row['board']} Standard {class_row['standard']} · MathGuide notes_")
    filename = f"chapter-{chapter['chapter_number']}-{_slug(chapter['title'])}.md"
    return Response(
        content="\n".join(lines),
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/{chapter_id}/pdf")
def upload_pdf(
    class_id: int,
    chapter_id: int,
    file: UploadFile = File(...),
    user=Depends(current_user),
    db=Depends(get_db),
):
    class_row = require_class(db, user["id"], class_id)
    require_chapter(db, class_row, chapter_id)
    name = (file.filename or "").lower()
    if not name.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Choose a PDF file.")
    data = file.file.read()
    if len(data) > MAX_PDF_BYTES:
        raise HTTPException(status_code=400, detail="PDF must be under 15 MB.")
    if not data.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="That file is not a PDF.")
    filename = f"chapter-{chapter_id}.pdf"
    (UPLOAD_DIR / filename).write_bytes(data)
    db.execute("UPDATE chapters SET pdf_path = ? WHERE id = ?", (filename, chapter_id))
    return {"ok": True, "has_pdf": True}


@router.get("/{chapter_id}/pdf")
def download_pdf(class_id: int, chapter_id: int, user=Depends(current_user), db=Depends(get_db)):
    class_row = require_class(db, user["id"], class_id)
    chapter = require_chapter(db, class_row, chapter_id)
    if not chapter["pdf_path"]:
        raise HTTPException(status_code=404, detail="No PDF is attached to this chapter.")
    path = UPLOAD_DIR / chapter["pdf_path"]
    if not path.exists():
        raise HTTPException(status_code=404, detail="The PDF file is missing on this computer.")
    filename = f"chapter-{chapter['chapter_number']}-{_slug(chapter['title'])}.pdf"
    return FileResponse(path, media_type="application/pdf", filename=filename)
