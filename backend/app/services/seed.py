import json
import re

from app.auth import hash_password
from app.config import ADMIN_EMAIL, ADMIN_NAME, ADMIN_PASSWORD
from app.content.curriculum import build_catalog
from app.content.templates import templates_for
from app.database import connect


def ensure_admin() -> None:
    conn = connect()
    try:
        row = conn.execute("SELECT id, role FROM users WHERE email = ?", (ADMIN_EMAIL,)).fetchone()
        if row is None:
            conn.execute(
                """
                INSERT INTO users (name, email, password_hash, role)
                VALUES (?, ?, ?, 'admin')
                """,
                (ADMIN_NAME, ADMIN_EMAIL, hash_password(ADMIN_PASSWORD)),
            )
            print(f"Admin account ready ({ADMIN_EMAIL}).")
        elif row["role"] != "admin":
            conn.execute("UPDATE users SET role = 'admin' WHERE id = ?", (row["id"],))
        conn.commit()
    finally:
        conn.close()


def sync_book_chapters() -> None:
    """Point Standards 6 and 7 at the current textbook chapter list."""
    conn = connect()
    try:
        grouped: dict[tuple[str, int], list[dict]] = {}
        for chapter in build_catalog():
            if chapter["standard"] not in (6, 7):
                continue
            grouped.setdefault((chapter["board"], chapter["standard"]), []).append(chapter)
        changed = 0
        for (board, standard), chapters in grouped.items():
            rows = conn.execute(
                """
                SELECT chapter_number, title FROM chapters
                WHERE board = ? AND standard = ?
                ORDER BY chapter_number
                """,
                (board, standard),
            ).fetchall()
            current = [(row["chapter_number"], row["title"]) for row in rows]
            wanted = [(chapter["chapter_number"], chapter["title"]) for chapter in chapters]
            if current == wanted:
                continue
            conn.execute(
                "DELETE FROM chapters WHERE board = ? AND standard = ?",
                (board, standard),
            )
            for chapter in chapters:
                _insert_chapter(conn, chapter)
            changed += 1
        if changed:
            conn.commit()
            print(f"Updated chapter lists for {changed} class books.")
    finally:
        conn.close()


def seed_if_empty() -> None:
    conn = connect()
    try:
        existing = conn.execute("SELECT COUNT(*) AS n FROM chapters").fetchone()["n"]
        if existing:
            print(f"MathGuide database ready ({existing} chapters).")
            return
        chapters = build_catalog()
        template_count = 0
        for chapter in chapters:
            template_count += _insert_chapter(conn, chapter)
        conn.commit()
        print(f"Seeded MathGuide: {len(chapters)} chapters, {template_count} question templates.")
    finally:
        conn.close()


def _insert_chapter(conn, chapter: dict) -> int:
    cur = conn.execute(
        """
        INSERT INTO chapters (
          board, standard, chapter_number, title, summary,
          content_md, formulas_json, topic
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            chapter["board"],
            chapter["standard"],
            chapter["chapter_number"],
            chapter["title"],
            chapter["summary"],
            chapter["content_md"],
            json.dumps(chapter["formulas"], ensure_ascii=False),
            chapter["topic"],
        ),
    )
    chapter_id = cur.lastrowid
    for index, heading, text in _chunks(chapter):
        conn.execute(
            """
            INSERT INTO chapter_chunks (chapter_id, chunk_index, heading, text)
            VALUES (?, ?, ?, ?)
            """,
            (chapter_id, index, heading, text),
        )
    count = 0
    for template in templates_for(chapter["topic"]):
        conn.execute(
            """
            INSERT INTO question_templates (
              chapter_id, qtype, prompt_template, params_json, answer_expr,
              options_template_json, solution_template, difficulty
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                chapter_id,
                template["qtype"],
                template["prompt_template"],
                json.dumps(template["params"]),
                template["answer_expr"],
                None,
                template["solution_template"],
                template["difficulty"],
            ),
        )
        count += 1
    return count


def _chunks(chapter: dict) -> list[tuple[int, str, str]]:
    formula_lines = "\n".join(f"{item['name']}: {item['expr']}" for item in chapter["formulas"])
    chunks = [
        (
            0,
            "Formula card",
            f"{chapter['title']}\n{chapter['summary']}\n{formula_lines}",
        )
    ]
    parts = re.split(r"\n(?=## )", chapter["content_md"])
    for index, part in enumerate(parts, start=1):
        text = part.strip()
        if not text:
            continue
        heading = chapter["title"]
        match = re.match(r"##\s+(.+)", text)
        if match:
            heading = match.group(1).strip()
        chunks.append((index, heading, text))
    return chunks
