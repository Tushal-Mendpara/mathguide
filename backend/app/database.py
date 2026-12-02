import sqlite3
from collections.abc import Iterator
from datetime import datetime, timezone

from app.config import DATA_DIR, DB_PATH, SCHEMA_PATH, TEXTBOOK_DIR, UPLOAD_DIR


def connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    TEXTBOOK_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    conn = connect()
    try:
        conn.executescript(schema)
        _migrate(conn)
        conn.commit()
    finally:
        conn.close()


def _migrate(conn: sqlite3.Connection) -> None:
    columns = {row[1] for row in conn.execute("PRAGMA table_info(users)")}
    if "role" not in columns:
        conn.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'student'")
    book_columns = {row[1] for row in conn.execute("PRAGMA table_info(textbooks)")}
    if book_columns and "question_status" not in book_columns:
        conn.execute("ALTER TABLE textbooks ADD COLUMN question_status TEXT NOT NULL DEFAULT 'empty'")
        conn.execute("ALTER TABLE textbooks ADD COLUMN question_error TEXT")
        conn.execute("ALTER TABLE textbooks ADD COLUMN question_built_at TEXT")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS chapter_book_notes (
          chapter_id INTEGER NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
          textbook_id INTEGER NOT NULL REFERENCES textbooks(id) ON DELETE CASCADE,
          content_md TEXT NOT NULL,
          created_at TEXT NOT NULL,
          PRIMARY KEY (chapter_id, textbook_id)
        )
        """
    )


def get_db() -> Iterator[sqlite3.Connection]:
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def as_dict(row: sqlite3.Row | None) -> dict | None:
    if row is None:
        return None
    return dict(row)


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()
