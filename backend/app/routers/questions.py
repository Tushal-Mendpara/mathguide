import json

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.database import as_dict, get_db, utcnow
from app.deps import current_user, require_chapter, require_class
from app.services.book_ai import generate_practice
from app.services.generator import build_items, humanize
from app.services.grader import answers_match
from app.services.llm import TutorUnavailable
from app.services.question_bank import bank_status, list_bank, start_build
from app.services.textbooks import get_textbook

router = APIRouter(tags=["questions"])


class TestIn(BaseModel):
    chapter_id: int | None = None
    count: int = Field(default=5, ge=1, le=15)
    timed: bool = False
    time_limit_sec: int | None = Field(default=None, ge=30, le=3600)


class AnswerIn(BaseModel):
    item_id: int
    answer: str = ""


class SubmitIn(BaseModel):
    answers: list[AnswerIn]


def _item_out(row, reveal: bool) -> dict:
    options = json.loads(row["options_json"]) if row["options_json"] else None
    data = {
        "id": row["id"],
        "prompt": row["prompt"],
        "options": options,
        "qtype": "mcq" if options else "numeric",
        "student_answer": row["student_answer"],
    }
    if reveal:
        data["correct_answer"] = row["correct_answer"]
        data["solution_text"] = row["solution_text"]
        data["is_correct"] = bool(row["is_correct"]) if row["is_correct"] is not None else False
    return data


def _test_out(db, test_row, reveal: bool) -> dict:
    items = db.execute(
        "SELECT * FROM test_items WHERE test_id = ? ORDER BY id",
        (test_row["id"],),
    ).fetchall()
    chapter_title = None
    if test_row["chapter_id"]:
        chapter = db.execute(
            "SELECT title, chapter_number FROM chapters WHERE id = ?",
            (test_row["chapter_id"],),
        ).fetchone()
        if chapter:
            chapter_title = f"Chapter {chapter['chapter_number']}: {chapter['title']}"
    return {
        "id": test_row["id"],
        "class_id": test_row["class_id"],
        "chapter_id": test_row["chapter_id"],
        "chapter_title": chapter_title,
        "timed": bool(test_row["timed"]),
        "time_limit_sec": test_row["time_limit_sec"],
        "started_at": test_row["started_at"],
        "submitted_at": test_row["submitted_at"],
        "score": test_row["score"],
        "total": test_row["total"],
        "items": [_item_out(row, reveal) for row in items],
    }


@router.get("/classes/{class_id}/questions")
def question_bank(
    class_id: int,
    chapter_id: int | None = None,
    user=Depends(current_user),
    db=Depends(get_db),
):
    class_row = require_class(db, user["id"], class_id)
    textbook_items = list_bank(db, class_row, chapter_id)
    if textbook_items is not None:
        if chapter_id is not None:
            require_chapter(db, class_row, chapter_id)
        return textbook_items
    if chapter_id is not None:
        require_chapter(db, class_row, chapter_id)
        rows = db.execute(
            """
            SELECT t.id, t.qtype, t.prompt_template, t.difficulty, c.id AS chapter_id,
                   c.title AS chapter_title, c.chapter_number
            FROM question_templates t
            JOIN chapters c ON c.id = t.chapter_id
            WHERE t.chapter_id = ?
            ORDER BY t.id
            """,
            (chapter_id,),
        ).fetchall()
    else:
        rows = db.execute(
            """
            SELECT t.id, t.qtype, t.prompt_template, t.difficulty, c.id AS chapter_id,
                   c.title AS chapter_title, c.chapter_number
            FROM question_templates t
            JOIN chapters c ON c.id = t.chapter_id
            WHERE c.board = ? AND c.standard = ?
            ORDER BY c.chapter_number, t.id
            """,
            (class_row["board"], class_row["standard"]),
        ).fetchall()
    items = []
    for row in rows:
        item = as_dict(row)
        item["pattern"] = humanize(item.pop("prompt_template"))
        item["source"] = "pattern"
        items.append(item)
    return items


def _practice_items(db, class_row, chapter_id: int | None, count: int) -> list[dict]:
    book = get_textbook(db, class_row["board"], int(class_row["standard"]))
    if book is not None:
        return generate_practice(db, class_row, chapter_id, count)
    return build_items(db, class_row, chapter_id, count)


@router.get("/classes/{class_id}/question-bank")
def question_bank_status(class_id: int, user=Depends(current_user), db=Depends(get_db)):
    class_row = require_class(db, user["id"], class_id)
    return bank_status(db, class_row)


@router.post("/classes/{class_id}/question-bank/build")
def question_bank_build(class_id: int, user=Depends(current_user), db=Depends(get_db)):
    class_row = require_class(db, user["id"], class_id)
    book = get_textbook(db, class_row["board"], int(class_row["standard"]))
    if book is None:
        raise HTTPException(status_code=400, detail="Upload the textbook for this class before building questions.")
    start_build(book["id"])
    status = bank_status(db, class_row)
    status["status"] = "building"
    return status


@router.post("/classes/{class_id}/tests")
def create_test(class_id: int, body: TestIn, user=Depends(current_user), db=Depends(get_db)):
    class_row = require_class(db, user["id"], class_id)
    if body.chapter_id is not None:
        require_chapter(db, class_row, body.chapter_id)
    try:
        items = _practice_items(db, class_row, body.chapter_id, body.count)
    except TutorUnavailable as exc:
        raise HTTPException(status_code=503, detail=exc.detail) from exc
    except RuntimeError:
        raise HTTPException(status_code=500, detail="Could not build a fresh question. Try again.")
    if not items:
        raise HTTPException(status_code=400, detail="This chapter does not have practice questions yet. Try another chapter or a mixed test.")
    started = utcnow()
    limit = body.time_limit_sec if body.timed else None
    if body.timed and limit is None:
        limit = 600
    cur = db.execute(
        """
        INSERT INTO tests (
          user_id, class_id, chapter_id, timed, time_limit_sec, started_at, total
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user["id"],
            class_id,
            body.chapter_id,
            1 if body.timed else 0,
            limit,
            started,
            len(items),
        ),
    )
    test_id = cur.lastrowid
    for item in items:
        db.execute(
            """
            INSERT INTO test_items (
              test_id, template_id, prompt, options_json, correct_answer, solution_text
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                test_id,
                item["template_id"],
                item["prompt"],
                json.dumps(item["options"]) if item["options"] else None,
                item["correct_answer"],
                item["solution_text"],
            ),
        )
    test = db.execute("SELECT * FROM tests WHERE id = ?", (test_id,)).fetchone()
    return _test_out(db, test, reveal=False)


@router.get("/classes/{class_id}/tests")
def list_tests(class_id: int, user=Depends(current_user), db=Depends(get_db)):
    require_class(db, user["id"], class_id)
    rows = db.execute(
        """
        SELECT t.id, t.chapter_id, t.timed, t.time_limit_sec, t.started_at, t.submitted_at,
               t.score, t.total, c.title AS chapter_title
        FROM tests t
        LEFT JOIN chapters c ON c.id = t.chapter_id
        WHERE t.user_id = ? AND t.class_id = ?
        ORDER BY t.id DESC
        """,
        (user["id"], class_id),
    ).fetchall()
    return [as_dict(row) for row in rows]


@router.get("/classes/{class_id}/tests/{test_id}")
def get_test(class_id: int, test_id: int, user=Depends(current_user), db=Depends(get_db)):
    require_class(db, user["id"], class_id)
    test = db.execute(
        "SELECT * FROM tests WHERE id = ? AND user_id = ? AND class_id = ?",
        (test_id, user["id"], class_id),
    ).fetchone()
    if test is None:
        raise HTTPException(status_code=404, detail="Test not found.")
    return _test_out(db, test, reveal=test["submitted_at"] is not None)


@router.post("/classes/{class_id}/tests/{test_id}/submit")
def submit_test(
    class_id: int,
    test_id: int,
    body: SubmitIn,
    user=Depends(current_user),
    db=Depends(get_db),
):
    require_class(db, user["id"], class_id)
    test = db.execute(
        "SELECT * FROM tests WHERE id = ? AND user_id = ? AND class_id = ?",
        (test_id, user["id"], class_id),
    ).fetchone()
    if test is None:
        raise HTTPException(status_code=404, detail="Test not found.")
    if test["submitted_at"]:
        raise HTTPException(status_code=400, detail="This test is already submitted.")
    answers = {item.item_id: item.answer.strip() for item in body.answers}
    rows = db.execute("SELECT * FROM test_items WHERE test_id = ?", (test_id,)).fetchall()
    correct = 0
    for row in rows:
        given = answers.get(row["id"], "")
        good = answers_match(given, row["correct_answer"])
        if good:
            correct += 1
        db.execute(
            "UPDATE test_items SET student_answer = ?, is_correct = ? WHERE id = ?",
            (given, 1 if good else 0, row["id"]),
        )
    submitted = utcnow()
    db.execute(
        "UPDATE tests SET score = ?, submitted_at = ? WHERE id = ?",
        (correct, submitted, test_id),
    )
    updated = db.execute("SELECT * FROM tests WHERE id = ?", (test_id,)).fetchone()
    return _test_out(db, updated, reveal=True)


@router.get("/classes/{class_id}/practice-sheet")
def practice_sheet(
    class_id: int,
    chapter_id: int | None = None,
    count: int = Query(default=5, ge=1, le=15),
    user=Depends(current_user),
    db=Depends(get_db),
):
    class_row = require_class(db, user["id"], class_id)
    chapter = None
    if chapter_id is not None:
        chapter = require_chapter(db, class_row, chapter_id)
    try:
        items = _practice_items(db, class_row, chapter_id, count)
    except TutorUnavailable as exc:
        raise HTTPException(status_code=503, detail=exc.detail) from exc
    if not items:
        raise HTTPException(status_code=400, detail="No practice questions for that selection.")
    title = (
        f"{chapter['title']}"
        if chapter
        else f"{class_row['board']} Standard {class_row['standard']} mixed practice"
    )
    lines = [
        f"# Practice sheet · {title}",
        "",
        f"{class_row['board']} Standard {class_row['standard']}",
        "",
    ]
    for index, item in enumerate(items, start=1):
        lines.append(f"## Question {index}")
        lines.append("")
        lines.append(item["prompt"])
        lines.append("")
        if item["options"]:
            for opt_index, option in enumerate(item["options"]):
                lines.append(f"- {chr(65 + opt_index)}. {option}")
            lines.append("")
    lines.append("## Answer key")
    lines.append("")
    for index, item in enumerate(items, start=1):
        lines.append(f"{index}. {item['correct_answer']}")
        lines.append("")
        lines.append(item["solution_text"])
        lines.append("")
    filename = "practice-sheet.md"
    return Response(
        content="\n".join(lines),
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
