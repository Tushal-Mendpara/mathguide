import re
from dataclasses import dataclass

from sympy import Eq, Poly, expand, simplify, solve, sqrt, sympify, symbols

x, y = symbols("x y")


@dataclass
class Solution:
    title: str
    steps: list[str]
    answer: str


def solve_message(message: str) -> Solution | None:
    text = message.strip()
    low = text.lower().replace("−", "-").replace("–", "-")
    for parser in (
        _percent,
        _complement,
        _supplement,
        _pythagoras,
        _triangle_angle,
        _circle,
        _trig_value,
        _tan_ratio,
        _system,
        _single_equation,
        _arithmetic,
    ):
        try:
            found = parser(low, text)
        except Exception:
            found = None
        if found is not None:
            return found
    return None


def format_solution(sol: Solution, citation: str | None) -> str:
    lines: list[str] = []
    if citation:
        lines.append(citation)
        lines.append("")
    lines.append(sol.title)
    lines.append("")
    for index, step in enumerate(sol.steps, start=1):
        lines.append(f"Step {index}. {step}")
    lines.append("")
    lines.append(f"Answer: {sol.answer}")
    return "\n".join(lines)


def pretty(value) -> str:
    value = simplify(value)
    if getattr(value, "is_integer", False) and value.is_integer:
        return str(int(value))
    if getattr(value, "is_rational", False) and value.is_rational:
        from sympy import Rational

        rat = Rational(value)
        if rat.q == 1:
            return str(int(rat.p))
        return f"{int(rat.p)}/{int(rat.q)}"
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)
    if abs(number - round(number)) < 1e-8:
        return str(round(number))
    return f"{number:.4g}"


def _nums(text: str) -> list[int]:
    return [int(n) for n in re.findall(r"-?\d+", text)]


def _percent(low: str, _text: str) -> Solution | None:
    match = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|percent)\s*of\s*(\d+(?:\.\d+)?)", low)
    if not match:
        return None
    p = float(match.group(1))
    n = float(match.group(2))
    value = p * n / 100
    return Solution(
        title=f"Find {pretty(p)}% of {pretty(n)}",
        steps=[
            f"{pretty(p)} percent means {pretty(p)}/100.",
            f"Multiply by {pretty(n)}: ({pretty(p)}/100) × {pretty(n)} = {pretty(value)}.",
        ],
        answer=pretty(value),
    )


def _complement(low: str, _text: str) -> Solution | None:
    match = re.search(r"complement(?:ary)?(?:\s+angle)?(?:\s+of)?\s*(\d+)", low)
    if not match:
        return None
    angle = int(match.group(1))
    if angle < 0 or angle > 90:
        return None
    return Solution(
        title=f"Complement of {angle}°",
        steps=[
            "Complementary angles add to 90°.",
            f"90 − {angle} = {90 - angle}.",
        ],
        answer=f"{90 - angle}°",
    )


def _supplement(low: str, _text: str) -> Solution | None:
    match = re.search(r"supplement(?:ary)?(?:\s+angle)?(?:\s+of)?\s*(\d+)", low)
    if not match:
        return None
    angle = int(match.group(1))
    if angle < 0 or angle > 180:
        return None
    return Solution(
        title=f"Supplement of {angle}°",
        steps=[
            "Supplementary angles add to 180°.",
            f"180 − {angle} = {180 - angle}.",
        ],
        answer=f"{180 - angle}°",
    )


def _triangle_angle(low: str, _text: str) -> Solution | None:
    if "triangle" not in low:
        return None
    if not re.search(r"third|missing|other angle|find the angle", low):
        if low.count("°") < 2 and len(_nums(low)) < 2:
            return None
        if not re.search(r"\bangles?\b", low):
            return None
    numbers = [n for n in _nums(low) if 0 < n < 180]
    if len(numbers) < 2:
        return None
    a, b = numbers[0], numbers[1]
    if a + b >= 180:
        return None
    third = 180 - a - b
    return Solution(
        title="Third angle of a triangle",
        steps=[
            "The three interior angles of a triangle add to 180°.",
            f"Third angle = 180 − {a} − {b} = {third}.",
        ],
        answer=f"{third}°",
    )


def _pythagoras(low: str, _text: str) -> Solution | None:
    if not re.search(r"hypotenuse|pythagoras|right triangle|right-angled", low):
        return None
    numbers = [n for n in _nums(low) if n > 0]
    if len(numbers) < 2:
        return None
    a, b = numbers[0], numbers[1]
    hyp = simplify(sqrt(a**2 + b**2))
    return Solution(
        title="Hypotenuse of a right triangle",
        steps=[
            "Pythagoras: hypotenuse² = leg² + leg².",
            f"hypotenuse² = {a}² + {b}² = {a**2 + b**2}.",
            f"hypotenuse = √{a**2 + b**2} = {pretty(hyp)}.",
        ],
        answer=f"{pretty(hyp)}",
    )


def _circle(low: str, _text: str) -> Solution | None:
    if "circle" not in low and "radius" not in low:
        return None
    match = re.search(r"radius\s*(?:is|of|=)?\s*(\d+(?:\.\d+)?)", low)
    if not match:
        match = re.search(r"(\d+(?:\.\d+)?)\s*cm", low)
    if not match:
        return None
    r = float(match.group(1))
    if re.search(r"circumference|perimeter|around", low):
        value = 2 * r
        return Solution(
            title=f"Circumference of a circle with radius {pretty(r)}",
            steps=[
                "Circumference = 2πr.",
                f"2π × {pretty(r)} = {pretty(value)}π.",
            ],
            answer=f"{pretty(value)}π",
        )
    if re.search(r"area", low):
        value = r * r
        return Solution(
            title=f"Area of a circle with radius {pretty(r)}",
            steps=[
                "Area = πr².",
                f"π × {pretty(r)}² = {pretty(value)}π.",
            ],
            answer=f"{pretty(value)}π",
        )
    return None


def _trig_value(low: str, _text: str) -> Solution | None:
    match = re.search(r"\b(sin|cos|tan)\s*\(?\s*(\d+)\s*°?\s*\)?", low)
    if not match:
        return None
    fn = match.group(1)
    angle = int(match.group(2)) % 360
    table = _standard_trig(angle)
    if table is None or table[fn] is None:
        return Solution(
            title=f"{fn} {angle}°",
            steps=[f"{fn} {angle}° is undefined for real class-10 values, or it is not a standard angle in this tutor."],
            answer="undefined",
        ) if table and table[fn] is None else None
    return Solution(
        title=f"{fn} {angle}°",
        steps=[
            "Use the standard-angle table for 0°, 30°, 45°, 60°, and 90°, and the sign of the quadrant.",
            f"{fn} {angle}° = {table[fn]}.",
        ],
        answer=str(table[fn]),
    )


def _standard_trig(angle: int) -> dict | None:
    base = {
        0: {"sin": "0", "cos": "1", "tan": "0"},
        30: {"sin": "1/2", "cos": "sqrt(3)/2", "tan": "1/sqrt(3)"},
        45: {"sin": "sqrt(2)/2", "cos": "sqrt(2)/2", "tan": "1"},
        60: {"sin": "sqrt(3)/2", "cos": "1/2", "tan": "sqrt(3)"},
        90: {"sin": "1", "cos": "0", "tan": None},
        180: {"sin": "0", "cos": "-1", "tan": "0"},
        270: {"sin": "-1", "cos": "0", "tan": None},
        360: {"sin": "0", "cos": "1", "tan": "0"},
    }
    if angle in base:
        return base[angle]
    return None


def _tan_ratio(low: str, _text: str) -> Solution | None:
    match = re.search(
        r"opposite(?:\s+side)?(?:\s+is)?\s*(\d+(?:\.\d+)?).{0,40}adjacent(?:\s+side)?(?:\s+is)?\s*(\d+(?:\.\d+)?)",
        low,
    )
    if not match or "tan" not in low:
        return None
    opp = float(match.group(1))
    adj = float(match.group(2))
    if adj == 0:
        return None
    value = simplify(sympify(opp) / sympify(adj))
    return Solution(
        title="Tangent from opposite and adjacent sides",
        steps=[
            "tan θ = opposite / adjacent.",
            f"tan θ = {pretty(opp)} / {pretty(adj)} = {pretty(value)}.",
        ],
        answer=pretty(value),
    )


def _system(low: str, text: str) -> Solution | None:
    equations = _extract_equations(text)
    if len(equations) < 2:
        return None
    parsed = []
    for raw in equations:
        try:
            left, right = _split_eq(raw)
        except Exception:
            continue
        if left.free_symbols <= {x, y} and right.free_symbols <= {x, y}:
            parsed.append((raw, left, right))
    if len(parsed) < 2:
        return None
    if not any(y in (left.free_symbols | right.free_symbols) for _, left, right in parsed):
        return None
    eqs = [Eq(left, right) for _, left, right in parsed[:2]]
    sols = solve(eqs, [x, y], dict=True)
    if not sols:
        return None
    sol = sols[0]
    sx, sy = pretty(sol[x]), pretty(sol[y])
    shown = [raw.strip() for raw, _, _ in parsed[:2]]
    return Solution(
        title="Pair of linear equations",
        steps=[
            f"First equation: {shown[0]}.",
            f"Second equation: {shown[1]}.",
            "Eliminate one variable by adding or subtracting, then substitute back.",
            f"The common solution is x = {sx} and y = {sy}.",
        ],
        answer=f"x = {sx}, y = {sy}",
    )


def _single_equation(low: str, text: str) -> Solution | None:
    if re.search(r"\b(sin|cos|tan)\b", low):
        return None
    equations = _extract_equations(text)
    if len(equations) != 1:
        return None
    raw = equations[0]
    left, right = _split_eq(raw)
    expr = expand(left - right)
    if expr.free_symbols - {x}:
        return None
    if expr.free_symbols == set():
        return None
    poly = Poly(expr, x)
    deg = int(poly.degree())
    if deg == 1:
        return _linear_steps(raw, poly)
    if deg == 2:
        return _quadratic_steps(raw, poly)
    return None


def _linear_steps(raw: str, poly: Poly) -> Solution:
    a = simplify(poly.coeff_monomial(x))
    b = simplify(poly.coeff_monomial(1))
    if a == 0:
        raise ValueError("not linear")
    sol = simplify(-b / a)
    b_text = pretty(b)
    if b_text.startswith("-"):
        combined = f"{pretty(a)}x − {b_text[1:]}"
    else:
        combined = f"{pretty(a)}x + {b_text}"
    return Solution(
        title=f"Solve {raw.strip()}",
        steps=[
            f"Move every term to one side: {combined} = 0.",
            f"The coefficient of x is {pretty(a)} and the constant is {b_text}.",
            f"Divide and change the sign of the constant: x = {pretty(sol)}.",
            f"Check by substituting x = {pretty(sol)} into {raw.strip()}.",
        ],
        answer=f"x = {pretty(sol)}",
    )


def _quadratic_steps(raw: str, poly: Poly) -> Solution:
    a = simplify(poly.coeff_monomial(x**2))
    b = simplify(poly.coeff_monomial(x))
    c = simplify(poly.coeff_monomial(1))
    disc = simplify(b**2 - 4 * a * c)
    steps = [
        f"Write the equation in standard form. a = {pretty(a)}, b = {pretty(b)}, c = {pretty(c)}.",
        f"Discriminant D = b² − 4ac = {pretty(disc)}.",
    ]
    if disc.is_real is False or (disc.is_real and disc < 0):
        steps.append("D is negative, so there is no real root.")
        return Solution(title=f"Solve {raw.strip()}", steps=steps, answer="no real root")
    root_disc = simplify(sqrt(disc))
    r1 = simplify((-b + root_disc) / (2 * a))
    r2 = simplify((-b - root_disc) / (2 * a))
    steps.append("Quadratic formula: x = (−b ± √D) / (2a).")
    if r1 == r2:
        steps.append(f"There is one repeated root, x = {pretty(r1)}.")
        answer = f"x = {pretty(r1)}"
    else:
        steps.append(f"The roots are x = {pretty(r1)} and x = {pretty(r2)}.")
        answer = f"x = {pretty(r1)} or x = {pretty(r2)}"
    steps.append(f"Sum of roots = {pretty(-b / a)}. Product of roots = {pretty(c / a)}.")
    return Solution(title=f"Solve {raw.strip()}", steps=steps, answer=answer)


def _arithmetic(low: str, text: str) -> Solution | None:
    cleaned = text.strip()
    cleaned = re.sub(r"^(what is|calculate|evaluate|find|compute)\s+", "", cleaned, flags=re.I)
    cleaned = cleaned.rstrip("?. ")
    if re.search(r"[a-zA-Z]", cleaned.replace("π", "")):
        return None
    if not re.search(r"\d", cleaned):
        return None
    expr = _prepare(cleaned)
    value = simplify(sympify(expr))
    if getattr(value, "free_symbols", None):
        return None
    return Solution(
        title=f"Evaluate {cleaned}",
        steps=[f"Compute the expression in the usual order of operations.", f"{cleaned} = {pretty(value)}."],
        answer=pretty(value),
    )


def _extract_equations(text: str) -> list[str]:
    text = text.replace("−", "-").replace("–", "-").replace("²", "^2").replace("³", "^3")
    pattern = re.compile(
        r"([0-9xXyYπ(][0-9xXyYπ+\-*/^().,\s]{0,60}=\s*-?[0-9xXyYπ(][0-9xXyYπ+\-*/^().,\s]{0,40})"
    )
    found = []
    for match in pattern.finditer(text):
        candidate = match.group(1).strip().rstrip(".,;")
        if candidate.count("=") == 1:
            found.append(candidate)
    return found


def _split_eq(raw: str):
    left_s, right_s = raw.split("=", 1)
    left = sympify(_prepare(left_s))
    right = sympify(_prepare(right_s))
    return left, right


def _prepare(expr: str) -> str:
    s = expr.strip().lower()
    s = s.replace("−", "-").replace("–", "-").replace("—", "-")
    s = s.replace("×", "*").replace("÷", "/").replace("·", "*")
    s = s.replace("²", "**2").replace("³", "**3")
    s = s.replace("^", "**")
    s = s.replace("π", "PI")
    s = s.replace("pi", "PI")
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"(\d)([a-z(])", r"\1*\2", s)
    s = re.sub(r"(\))([0-9a-z])", r"\1*\2", s)
    s = re.sub(r"([a-z])(\()", r"\1*\2", s)
    s = s.replace("PI", "(pi)")
    return s
