import sqlite3

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.auth import read_token
from app.database import get_db

bearer = HTTPBearer(auto_error=False)


def current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: sqlite3.Connection = Depends(get_db),
) -> sqlite3.Row:
    if creds is None:
        raise HTTPException(status_code=401, detail="Please log in.")
    user_id = read_token(creds.credentials)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Please log in again.")
    user = db.execute(
        "SELECT id, name, email, role, created_at FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    if user is None:
        raise HTTPException(status_code=401, detail="Please log in again.")
    return user


def require_admin(user: sqlite3.Row = Depends(current_user)) -> sqlite3.Row:
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Only the admin can do that.")
    return user


def require_class(db: sqlite3.Connection, user_id: int, class_id: int) -> sqlite3.Row:
    row = db.execute(
        "SELECT * FROM classes WHERE id = ? AND user_id = ?",
        (class_id, user_id),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Class not found.")
    return row


def require_chapter(db: sqlite3.Connection, class_row: sqlite3.Row, chapter_id: int) -> sqlite3.Row:
    row = db.execute(
        """
        SELECT * FROM chapters
        WHERE id = ? AND board = ? AND standard = ?
        """,
        (chapter_id, class_row["board"], class_row["standard"]),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Chapter not found in this class.")
    return row
