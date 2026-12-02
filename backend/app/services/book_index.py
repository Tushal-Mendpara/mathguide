"""Map textbook pages to syllabus chapters and pick the chapter a question is about."""

import re

from app.content.curriculum import TOPICS
from app.services.retrieval import content_tokens

CHAPTER_HEAD = re.compile(r"\bCHAPTER\s+(\d+)\b", re.I)

# Extra signals for questions that never say the chapter title.
HINTS: list[tuple[re.Pattern[str], set[str]]] = [
    (
        re.compile(
            r"polynomial|binomial|monomial|coefficient|factoris|factoriz|remainder|"
            r"\bx\s*[\^²]|\([^)]*\)\s*(?:and\s+)?\(",
            re.I,
        ),
        {"polynomials", "algebraic_expressions", "factorisation"},
    ),
    (
        re.compile(r"\brational numbers?\b|\birrational\b|\bterminating\b|\brecurring\b", re.I),
        {"rationals", "real_numbers"},
    ),
    (
        re.compile(r"linear equation|two variables|\bx\s*\+\s*y\b", re.I),
        {"linear_two", "linear_one", "linear_pair"},
    ),
    (re.compile(r"\bquadrant\b|\bcoordinate\b|\bmidpoint\b", re.I), {"coordinate", "graphs"}),
    (re.compile(r"\bheron\b|semi-?\s*perimeter", re.I), {"heron"}),
    (re.compile(r"\bprobability\b|\boutcome\b", re.I), {"probability"}),
    (re.compile(r"\barithmetic progression\b|\bcommon difference\b", re.I), {"ap"}),
    (re.compile(r"\bquadratic\b", re.I), {"quadratic"}),
    (re.compile(r"\btrigonometry\b|\bsin\b|\bcos\b|\btan\b", re.I), {"trigonometry", "trig_apps"}),
]


def heading_number(text: str) -> int | None:
    """A chapter opener, not a later sentence that mentions another chapter."""
    match = CHAPTER_HEAD.search(text[:220])
    if match is None or match.start() > 80:
        return None
    return int(match.group(1))


def assign_chapters(chunks, chapters=None) -> dict[int, int]:
    """Page number to the syllabus chapter, kept until the next chapter opener.

    The match uses the title printed beside CHAPTER, so a book whose own
    numbering differs from the desk still lines up. A heading we cannot place
    does not stay stuck on the previous chapter.
    """
    current = None
    found: dict[int, int] = {}
    for row in chunks:
        if heading_number(row["text"]) is not None:
            matched = _match_heading(row["text"], chapters or [])
            if matched is not None:
                current = matched
            elif chapters:
                current = None
            else:
                current = heading_number(row["text"])
        if current is not None:
            found[row["page_number"]] = current
    return found


def _heading_window(text: str) -> str:
    match = CHAPTER_HEAD.search(text[:220])
    if match is None:
        return text[:120]
    rest = text[match.start() :]
    lines = [line.strip() for line in rest.splitlines() if line.strip()][:2]
    window = re.split(r"\d+\.\d+", " ".join(lines))[0]
    return re.sub(r"([A-Za-z]{3,})\s+([A-Za-z])\b", r"\1\2", window)


def _match_heading(text: str, chapters) -> int | None:
    if not chapters:
        return None
    window = set(content_tokens(_heading_window(text)))
    best_score = 0
    best_number = None
    tied = False
    for chapter in chapters:
        terms = set(content_tokens(chapter["title"])) - {"introduction", "understanding", "using"}
        score = len(window & terms)
        if score > best_score:
            best_score = score
            best_number = int(chapter["chapter_number"])
            tied = False
        elif score == best_score and score > 0:
            tied = True
    if tied or best_score < 1:
        return None
    return best_number


def _terms(chapter) -> set[str]:
    terms = set(content_tokens(chapter["title"]))
    info = TOPICS.get(chapter["topic"] or "", {})
    for alias in info.get("aliases", []):
        terms.update(content_tokens(alias))
    return terms


def focus_chapter(query: str, chapters) -> int | None:
    """The syllabus chapter this question belongs to, when one chapter is clearly ahead."""
    if not chapters:
        return None
    query_terms = set(content_tokens(query))
    hinted = set()
    for pattern, topics in HINTS:
        if pattern.search(query):
            hinted.update(topics)
    scored: list[tuple[int, int]] = []
    for chapter in chapters:
        score = len(query_terms & _terms(chapter))
        if chapter["topic"] in hinted:
            score += 4
        scored.append((score, int(chapter["chapter_number"])))
    scored.sort(reverse=True)
    best, number = scored[0]
    second = scored[1][0] if len(scored) > 1 else 0
    if best < 1 or best == second:
        return None
    return number
