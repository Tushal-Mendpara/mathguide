import re

from app.services.generator import build_items
from app.services.guardrails import chapter_words, class_topics, classify, classify_textbook, focus_message
from app.services.llm import configured, generate
from app.services.retrieval import content_tokens, is_relevant, search_chunks
from app.services.solver import format_solution, solve_message
from app.services.textbooks import GENERIC, get_textbook, search_chunks as search_textbook

SIMILAR = re.compile(
    r"(similar|another|fresh|new)\s+(problem|question|sum)|"
    r"practice\s+question|give me a (problem|question)",
    re.I,
)


def reply(conn, class_row, message: str, user_id: int | None = None) -> tuple[str, int]:
    board = class_row["board"]
    standard = int(class_row["standard"])
    book = get_textbook(conn, board, standard)
    if book is not None:
        return _from_textbook(conn, class_row, book, message, user_id)
    topics = class_topics(conn, board, standard)
    words = chapter_words(conn, board, standard, topics)
    allowed, refusal = classify(message, board, standard, topics, words)
    if not allowed:
        return refusal, 1

    if SIMILAR.search(message):
        return _similar(conn, class_row), 0

    hits = search_chunks(conn, board, standard, message, limit=3)
    best = hits[0] if hits else None
    citation = _citation(message, best)

    solved = solve_message(message)
    if solved is not None:
        return format_solution(solved, citation), 0

    if is_relevant(message, best):
        excerpt = best["text"].strip()
        if len(excerpt) > 1400:
            excerpt = excerpt[:1400].rsplit(" ", 1)[0] + "…"
        body = (
            f"From Chapter {best['chapter_number']}: {best['title']}\n"
            f"{best['heading']}\n\n"
            f"{excerpt}\n\n"
            "If you want a worked solution, send the equation or the numbers to calculate."
        )
        return body, 0

    return focus_message(board, standard), 1


def _from_textbook(conn, class_row, book, message: str, user_id: int | None) -> tuple[str, int]:
    board = class_row["board"]
    standard = int(class_row["standard"])
    topics = class_topics(conn, board, standard)
    allowed, refusal = classify_textbook(message, board, standard, topics)
    if not allowed:
        return refusal, 1

    query = _retrieval_query(conn, class_row["id"], user_id, message)
    hits = search_textbook(conn, book["id"], query, limit=4)
    if not hits:
        return (
            f"I could not find that in the {board} Standard {standard} textbook. "
            "Ask about a chapter, a formula, or an exercise from this book."
        ), 1

    pages = sorted({hit["page_number"] for hit in hits})
    page_list = ", ".join(str(page) for page in pages)
    if not configured():
        return (
            f"I found related pages in the {board} Standard {standard} textbook "
            f"(pages {page_list}), but the open-source model is not connected yet. "
            "An admin needs to add the API key."
        ), 0

    passages = "\n\n".join(f"[Page {hit['page_number']}]\n{hit['text']}" for hit in hits)
    system = (
        f"You are MathGuide, the maths tutor for {board} Standard {standard}. "
        "Answer only from the textbook passages. Explain in your own words and keep any direct quotation to one short sentence. "
        "If the passages do not contain the answer, say that this textbook does not cover the question. "
        "Do not use facts that are not in the passages. "
        "If the question is not about the mathematics in these passages, refuse in one sentence. "
        "Show the working for a calculation. Mention the page numbers you used."
    )
    user_text = f"Textbook passages:\n{passages}\n\nStudent question:\n{message.strip()}"
    answer = generate(system, user_text).strip()
    if not answer.endswith(f"pages {page_list}.") and f"page {pages[0]}" not in answer.lower():
        answer = f"{answer}\n\nTextbook pages used: {page_list}."
    return answer, 0


def _retrieval_query(conn, class_id: int, user_id: int | None, message: str) -> str:
    if re.search(r"\d|[=^()]|\bx\b", message, re.I):
        return message
    specific = set(content_tokens(message)) - GENERIC
    if len(specific) >= 2 or user_id is None:
        return message
    previous = conn.execute(
        """
        SELECT content FROM chat_messages
        WHERE user_id = ? AND class_id = ? AND role = 'user'
        ORDER BY id DESC
        LIMIT 1
        """,
        (user_id, class_id),
    ).fetchone()
    if previous is None:
        return message
    return f"{previous['content']}\n{message}"


def _citation(query: str, hit: dict | None) -> str | None:
    if not is_relevant(query, hit):
        return None
    query_terms = set(content_tokens(query))
    doc_terms = set(content_tokens(f"{hit['title']} {hit['heading']} {hit['text']}"))
    overlap = query_terms & doc_terms
    generic = {"solve", "calculate", "value", "formula", "number", "find", "answer", "example", "equation"}
    if not (overlap - generic):
        return None
    return f"From Chapter {hit['chapter_number']}: {hit['title']}."


def _similar(conn, class_row) -> str:
    try:
        items = build_items(conn, class_row, None, 1)
    except RuntimeError:
        items = []
    if not items:
        return (
            f"There is no practice pattern saved for {class_row['board']} "
            f"Standard {class_row['standard']} yet. Ask about a formula or an equation instead."
        )
    item = items[0]
    lines = [
        f"Here is a fresh problem in the style of {class_row['board']} Standard {class_row['standard']}.",
        "",
        item["prompt"],
    ]
    if item["options"]:
        lines.append("")
        for index, option in enumerate(item["options"]):
            lines.append(f"{chr(65 + index)}. {option}")
    lines.extend(["", "Worked solution:", item["solution_text"], "", f"Answer: {item['correct_answer']}"])
    return "\n".join(lines)
