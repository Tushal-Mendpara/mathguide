import math
import re
from collections import Counter

TOKEN = re.compile(r"[a-z0-9]+")
STOP = {
    "the", "a", "an", "of", "to", "and", "for", "in", "on", "is", "are", "was",
    "what", "how", "why", "when", "find", "please", "me", "my", "this", "that",
    "with", "from", "your", "you", "can", "its", "it", "be", "or", "if", "do",
    "does", "class", "standard", "chapter", "notes", "explain", "tell", "about",
    "into", "than", "then", "so", "as", "at", "by", "we", "our",
}


def stem(word: str) -> str:
    if len(word) > 4 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def tokenize(text: str) -> list[str]:
    return [stem(tok) for tok in TOKEN.findall(text.lower())]


def content_tokens(text: str) -> list[str]:
    return [tok for tok in tokenize(text) if tok not in STOP and len(tok) > 2]


def score_documents(query: str, documents: list[str]) -> list[float]:
    return _bm25(content_tokens(query), [content_tokens(doc) for doc in documents])


def search_chunks(conn, board: str, standard: int, query: str, limit: int = 3) -> list[dict]:
    rows = conn.execute(
        """
        SELECT c.id AS chapter_id, c.chapter_number, c.title, c.topic,
               k.heading, k.text
        FROM chapter_chunks k
        JOIN chapters c ON c.id = k.chapter_id
        WHERE c.board = ? AND c.standard = ?
        """,
        (board, standard),
    ).fetchall()
    docs = [content_tokens(f"{row['title']} {row['heading']} {row['text']}") for row in rows]
    scores = _bm25(content_tokens(query), docs)
    query_terms = set(content_tokens(query))
    for index, row in enumerate(rows):
        title_terms = set(content_tokens(f"{row['title']} {row['heading']}"))
        scores[index] += 1.4 * len(query_terms & title_terms)
        if (
            row["topic"] == "circles"
            and "circle" in query_terms
            and "sector" not in query_terms
            and "arc" not in query_terms
            and query_terms & {"area", "circumference", "radius", "diameter"}
        ):
            scores[index] += 3
        if row["topic"] == "circle_areas" and "sector" not in query_terms and "arc" not in query_terms:
            scores[index] -= 2
    ranked = sorted(range(len(rows)), key=lambda i: scores[i], reverse=True)
    hits = []
    for index in ranked[:limit]:
        if scores[index] <= 0:
            continue
        row = rows[index]
        hits.append(
            {
                "chapter_id": row["chapter_id"],
                "chapter_number": row["chapter_number"],
                "title": row["title"],
                "topic": row["topic"],
                "heading": row["heading"],
                "text": row["text"],
                "score": scores[index],
            }
        )
    return hits


def is_relevant(query: str, hit: dict | None) -> bool:
    if hit is None:
        return False
    query_terms = set(content_tokens(query))
    doc_terms = set(content_tokens(f"{hit['title']} {hit['heading']} {hit['text']}"))
    return bool(query_terms & doc_terms)


def _bm25(query: list[str], docs: list[list[str]], k1: float = 1.5, b: float = 0.75) -> list[float]:
    if not docs:
        return []
    n = len(docs)
    avg = sum(len(doc) for doc in docs) / n or 1
    df: Counter[str] = Counter()
    for doc in docs:
        df.update(set(doc))
    scores = []
    q_counts = Counter(query)
    for doc in docs:
        if not query or not doc:
            scores.append(0.0)
            continue
        tf = Counter(doc)
        score = 0.0
        for term, qf in q_counts.items():
            if term not in tf:
                continue
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            freq = tf[term]
            denom = freq + k1 * (1 - b + b * len(doc) / avg)
            score += idf * (freq * (k1 + 1) / denom) * (qf / qf)
        scores.append(score)
    return scores
