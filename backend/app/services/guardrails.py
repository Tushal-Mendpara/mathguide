import re

from app.content.curriculum import aliases_for

GREETING = re.compile(
    r"^(hi|hii|hello|hey|yo|thanks|thank you|thankyou|bye|goodbye|good morning|"
    r"good afternoon|good evening|good night|how are you|what's up|whats up|"
    r"sup|help me|ok|okay|cool)[.!? ]*$",
    re.I,
)
GK = re.compile(
    r"\b(president|prime minister|capital of|weather|joke|movie|song|cricket|"
    r"football|poem|story|politics|celebrity|photosynthesis|shakespeare|"
    r"girlfriend|boyfriend|birthday|video game|who is|who was|netflix|"
    r"instagram|youtube)\b|\bhistory of\b",
    re.I,
)
STRONG = re.compile(
    r"\b(solve|simplify|factor|factorise|factorize|expand|calculate|evaluate|"
    r"find|formula|explain|prove|graph|plot|area|perimeter|volume|angle|"
    r"equation|similar|practice|hypotenuse|radius|circumference|mean|median|"
    r"probability|percent|percentage|ratio|fraction|integer|triangle|circle|"
    r"square|cube|root|value|degree|complement|supplement|sin|cos|tan)\b",
    re.I,
)
CONCEPT = re.compile(
    r"\b(what|why|how|define|meaning|formula|rule|property|example|notes|"
    r"difference|identity|theorem)\b",
    re.I,
)
EQUATION = re.compile(
    r"(\d\s*x)|([xyz]\s*[\^²])|([xyz]\s*[+\-*/=])|([=]\s*-?\d)|"
    r"(\d+\s*[+\-*/]\s*-?\d+)|(\b(sin|cos|tan)\s*\(?\s*\d)",
    re.I,
)

# Empty required-topic set means the topic is outside Standards 6–10.
TRIGGERS: list[tuple[re.Pattern[str], set[str]]] = [
    (re.compile(r"\bcalculus\b", re.I), set()),
    (re.compile(r"\bderivatives?\b", re.I), set()),
    (re.compile(r"\bintegrals?\b|\bintegration\b|\bdifferentiation\b", re.I), set()),
    (re.compile(r"\bmatrices\b|\bmatrix\b|\bdeterminants?\b", re.I), set()),
    (re.compile(r"\bcomplex numbers?\b", re.I), set()),
    (re.compile(r"\blogarithms?\b", re.I), set()),
    (re.compile(r"\btrigonometry\b|\bsine\b|\bcosine\b|\btangent\b", re.I), {"trigonometry", "trig_apps"}),
    (re.compile(r"\b(sin|cos|tan)\s*\(?\s*\d", re.I), {"trigonometry", "trig_apps"}),
    (re.compile(r"\bquadratic equations?\b", re.I), {"quadratic"}),
    (re.compile(r"\barithmetic progressions?\b", re.I), {"ap"}),
    (re.compile(r"\bprobability\b", re.I), {"probability"}),
    (re.compile(r"\bpolynomials?\b", re.I), {"polynomials"}),
    (re.compile(r"\bcongruent\b|\bcongruence\b", re.I), {"congruence", "triangles"}),
    (re.compile(r"\brational numbers?\b", re.I), {"rationals", "real_numbers"}),
    (re.compile(r"\birrational numbers?\b", re.I), {"real_numbers"}),
]

TITLE_SKIP = {
    "introduction", "understanding", "basic", "their", "with", "from", "this",
    "that", "some", "related", "ideas", "properties", "applications", "practical",
    "visualising", "playing", "knowing", "using", "into", "pair",
}


def focus_message(board: str, standard: int) -> str:
    return (
        f"I can only help with maths from your {board} Standard {standard} syllabus. "
        "Please ask about a chapter, a formula, or a problem to solve."
    )


def outside_message(board: str, standard: int) -> str:
    return (
        f"That topic is not part of {board} Standard {standard} maths. "
        "Let's stay with the chapters in this class."
    )


def class_topics(conn, board: str, standard: int) -> set[str]:
    rows = conn.execute(
        "SELECT topic FROM chapters WHERE board = ? AND standard = ?",
        (board, standard),
    ).fetchall()
    return {row["topic"] for row in rows}


def chapter_words(conn, board: str, standard: int, topics: set[str]) -> set[str]:
    words = set(aliases_for(topics))
    rows = conn.execute(
        "SELECT title FROM chapters WHERE board = ? AND standard = ?",
        (board, standard),
    ).fetchall()
    for row in rows:
        for token in re.findall(r"[a-z]{5,}", row["title"].lower()):
            if token not in TITLE_SKIP:
                words.add(token)
    return words


def mentions_syllabus(text: str, words: set[str]) -> bool:
    tokens = set(re.findall(r"[a-z0-9]{4,}", text.lower()))
    for token in tokens:
        for word in words:
            if token == word or word.startswith(token) or token.startswith(word):
                return True
            if token in word or word in token:
                return True
    return False


def is_outside(text: str, topics: set[str]) -> bool:
    for pattern, required in TRIGGERS:
        if pattern.search(text) and not (required & topics):
            return True
    return False


def classify_textbook(message: str, board: str, standard: int, topics: set[str]) -> tuple[bool, str]:
    """Allow the question through to textbook retrieval.

    Greetings, general knowledge, and topics outside this standard are refused
    here. Whether the question is actually in the uploaded book is decided by retrieval.
    """
    text = message.strip()
    if not text or GREETING.match(text):
        return False, focus_message(board, standard)
    if is_outside(text, topics):
        return False, outside_message(board, standard)
    if GK.search(text) and not EQUATION.search(text):
        return False, focus_message(board, standard)
    return True, ""


def classify(message: str, board: str, standard: int, topics: set[str], words: set[str]) -> tuple[bool, str]:
    text = message.strip()
    if not text:
        return False, focus_message(board, standard)
    if GREETING.match(text):
        return False, focus_message(board, standard)
    if is_outside(text, topics):
        return False, outside_message(board, standard)
    if GK.search(text) and not EQUATION.search(text):
        return False, focus_message(board, standard)
    math_like = bool(STRONG.search(text) or EQUATION.search(text))
    on_syllabus = mentions_syllabus(text, words)
    if math_like or (on_syllabus and (CONCEPT.search(text) or math_like or EQUATION.search(text))):
        return True, ""
    if on_syllabus and len(text.split()) <= 6:
        return True, ""
    return False, focus_message(board, standard)
