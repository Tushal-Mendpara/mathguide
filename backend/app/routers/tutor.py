from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.database import as_dict, get_db, utcnow
from app.deps import current_user, require_class
from app.services.llm import TutorUnavailable
from app.services.tutor import reply

router = APIRouter(prefix="/classes/{class_id}/chat", tags=["tutor"])


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


@router.get("")
def history(class_id: int, user=Depends(current_user), db=Depends(get_db)):
    require_class(db, user["id"], class_id)
    rows = db.execute(
        """
        SELECT id, role, content, rejected, created_at
        FROM chat_messages
        WHERE user_id = ? AND class_id = ?
        ORDER BY id
        """,
        (user["id"], class_id),
    ).fetchall()
    items = []
    for row in rows:
        item = as_dict(row)
        item["rejected"] = bool(item["rejected"])
        items.append(item)
    return items


@router.post("")
def send(class_id: int, body: ChatIn, user=Depends(current_user), db=Depends(get_db)):
    class_row = require_class(db, user["id"], class_id)
    message = body.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Type a maths question first.")
    try:
        content, rejected = reply(db, class_row, message, user["id"])
    except TutorUnavailable as exc:
        raise HTTPException(status_code=503, detail=exc.detail) from exc
    now = utcnow()
    db.execute(
        """
        INSERT INTO chat_messages (user_id, class_id, role, content, rejected, created_at)
        VALUES (?, ?, 'user', ?, 0, ?)
        """,
        (user["id"], class_id, message, now),
    )
    cur = db.execute(
        """
        INSERT INTO chat_messages (user_id, class_id, role, content, rejected, created_at)
        VALUES (?, ?, 'assistant', ?, ?, ?)
        """,
        (user["id"], class_id, content, rejected, now),
    )
    saved = db.execute(
        "SELECT id, role, content, rejected, created_at FROM chat_messages WHERE id = ?",
        (cur.lastrowid,),
    ).fetchone()
    item = as_dict(saved)
    item["rejected"] = bool(item["rejected"])
    return item
