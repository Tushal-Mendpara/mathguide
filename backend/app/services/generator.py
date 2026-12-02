import json
import random
import re

from sympy import Rational, simplify, sympify

from app.services.grader import answers_match

PAIRS = [
    (3, 4, 5),
    (5, 12, 13),
    (6, 8, 10),
    (7, 24, 25),
    (8, 15, 17),
    (9, 12, 15),
    (9, 40, 41),
    (12, 16, 20),
    (12, 35, 37),
    (15, 20, 25),
    (15, 36, 39),
    (18, 24, 30),
]
DISTANCES = [
    (0, 0, 3, 4, 5),
    (1, 2, 4, 6, 5),
    (0, 0, 6, 8, 10),
    (2, 1, 2, 8, 7),
    (-1, -1, 2, 3, 5),
    (0, 0, 5, 12, 13),
    (1, 1, 7, 9, 10),
]


def render_template(row) -> dict:
    params = json.loads(row["params_json"])
    values, answer = _sample(row["answer_expr"], params)
    display = _display_map(values, answer)
    prompt = _fill(row["prompt_template"], display)
    solution = _fill(row["solution_template"], display)
    options = _options(row["qtype"], params, answer)
    return {
        "template_id": row["id"],
        "qtype": row["qtype"],
        "prompt": prompt,
        "options": options,
        "correct_answer": answer,
        "solution_text": solution,
    }


def build_items(conn, class_row, chapter_id: int | None, count: int) -> list[dict]:
    count = max(1, min(count, 15))
    if chapter_id is None:
        rows = conn.execute(
            """
            SELECT t.*
            FROM question_templates t
            JOIN chapters c ON c.id = t.chapter_id
            WHERE c.board = ? AND c.standard = ?
            """,
            (class_row["board"], class_row["standard"]),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM question_templates WHERE chapter_id = ?",
            (chapter_id,),
        ).fetchall()
    if not rows:
        return []
    chosen = []
    used_prompts: set[str] = set()
    pool = list(rows)
    guard = 0
    while len(chosen) < count and guard < count * 12:
        guard += 1
        row = random.choice(pool)
        item = render_template(row)
        if item["prompt"] in used_prompts:
            continue
        used_prompts.add(item["prompt"])
        chosen.append(item)
    if len(chosen) < count:
        while len(chosen) < count:
            chosen.append(render_template(random.choice(pool)))
    return chosen


def humanize(template: str) -> str:
    return re.sub(r"\{[a-z0-9_]+\}", "□", template)


def _sample(answer_expr: str, params: dict) -> tuple[dict, str]:
    kind = params.get("_kind", "integer")
    last_error = "Could not build a question."
    for _ in range(200):
        values = _sample_params(params)
        try:
            if kind == "text" or str(answer_expr).startswith("text:"):
                answer = _text_answer(answer_expr, values)
            else:
                answer = _canonical(_eval(answer_expr, values))
                if kind == "integer" and not _is_int_text(answer):
                    continue
                if params.get("_positive") and _signed_value(answer) <= 0:
                    continue
                if "s" in values and "d" in values and values["s"] <= values["d"]:
                    continue
        except Exception as exc:
            last_error = str(exc)
            continue
        return values, answer
    raise RuntimeError(last_error)


def _sample_params(params: dict) -> dict:
    sampler = params.get("_sampler")
    if sampler == "pythag_pair":
        a, b, c = random.choice(PAIRS)
        if random.random() < 0.5:
            a, b = b, a
        return {"a": a, "b": b, "c": c}
    if sampler == "quad":
        while True:
            p = random.randint(-8, 8)
            q = random.randint(-8, 8)
            if p == 0 or q == 0 or p == q:
                continue
            return {"p": p, "q": q, "b": -(p + q), "c": p * q, "greater": max(p, q)}
    if sampler == "quadrant":
        def nonzero() -> int:
            value = random.randint(-6, 6)
            return value if value != 0 else 1

        return {"x": nonzero(), "y": nonzero()}
    if sampler == "distance":
        x1, y1, x2, y2, dist = random.choice(DISTANCES)
        return {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "dist": dist}
    values = {}
    for key, rule in params.items():
        if key.startswith("_"):
            continue
        if "choices" in rule:
            values[key] = random.choice(rule["choices"])
        else:
            values[key] = random.randint(int(rule["min"]), int(rule["max"]))
    return values


def _eval(expr: str, values: dict):
    prepared = expr.replace("^", "**")
    return simplify(sympify(prepared).subs(values))


def _text_answer(expr: str, values: dict) -> str:
    kind = expr.split(":", 1)[-1]
    if kind == "sin":
        return {0: "0", 30: "1/2", 45: "sqrt(2)/2", 60: "sqrt(3)/2", 90: "1"}[int(values["angle"])]
    if kind == "quadrant":
        xv, yv = values["x"], values["y"]
        if xv > 0 and yv > 0:
            return "I"
        if xv < 0 and yv > 0:
            return "II"
        if xv < 0 and yv < 0:
            return "III"
        return "IV"
    raise ValueError(expr)


def _canonical(value) -> str:
    value = simplify(value)
    if getattr(value, "is_integer", False) and value.is_integer:
        return str(int(value))
    if getattr(value, "is_rational", False) and value.is_rational:
        rat = Rational(value)
        if rat.q == 1:
            return str(int(rat.p))
        return f"{int(rat.p)}/{int(rat.q)}"
    number = float(value)
    if abs(number - round(number)) < 1e-8:
        return str(round(number))
    return f"{number:.4g}"


def _is_int_text(answer: str) -> bool:
    return bool(re.fullmatch(r"-?\d+", answer))


def _signed_value(answer: str) -> float:
    return float(sympify(answer))


def _display_map(values: dict, answer: str) -> dict:
    display = {key: value for key, value in values.items()}
    for key, value in list(values.items()):
        if isinstance(value, (int, float)):
            display[f"{key}abs"] = abs(value)
    display["answer"] = answer
    return display


def _fill(template: str, values: dict) -> str:
    class Safe(dict):
        def __missing__(self, key):
            return "{" + key + "}"

    rendered = template.format_map(Safe(values))
    return "\n".join(_tidy(line) for line in rendered.split("\n"))


def _tidy(text: str) -> str:
    previous = None
    current = text
    while current != previous:
        previous = current
        current = re.sub(r"\+\s*\+", "+ ", current)
        current = re.sub(r"\+\s*-", "- ", current)
        current = re.sub(r"-\s*-", "+ ", current)
        current = re.sub(r"=\s*\+", "= ", current)
    return re.sub(r"[ ]{2,}", " ", current).strip()


def _options(qtype: str, params: dict, answer: str) -> list[str] | None:
    if qtype != "mcq":
        return None
    fixed = params.get("_fixed_options")
    if fixed:
        options = list(fixed)
        if answer not in options:
            options[0] = answer
        random.shuffle(options)
        return options
    options = [answer]
    try:
        number = float(sympify(answer))
    except Exception:
        number = None
    if number is not None:
        for delta in (1, -1, 2, -2, 3, -3, 5, 10):
            alt = _canonical(number + delta)
            if alt not in options and not answers_match(alt, answer):
                options.append(alt)
            if len(options) == 4:
                break
    for filler in ("0", "1", "-1", "2"):
        if len(options) >= 4:
            break
        if filler not in options:
            options.append(filler)
    random.shuffle(options)
    return options[:4]
