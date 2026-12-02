from sympy import sympify


def normalize(value: str | None) -> str:
    if value is None:
        return ""
    text = value.strip().lower().replace(" ", "")
    text = text.replace("−", "-").replace("–", "-")
    text = text.replace("√", "sqrt").replace("π", "pi")
    text = text.replace("°", "")
    if text.endswith(".0"):
        text = text[:-2]
    return text


def answers_match(given: str | None, correct: str | None) -> bool:
    left = normalize(given)
    right = normalize(correct)
    if not left or not right:
        return False
    if left == right:
        return True
    aliases = {
        "1/2": {"0.5", ".5"},
        "sqrt(2)/2": {"1/sqrt(2)", "0.7071", "0.707"},
        "sqrt(3)/2": {"0.866", "0.8660"},
        "sqrt(3)": {"1.732"},
        "1/sqrt(3)": {"sqrt(3)/3"},
    }
    if left in aliases.get(right, set()) or right in aliases.get(left, set()):
        return True
    try:
        return abs(float(sympify(left) - sympify(right))) < 1e-2
    except Exception:
        return False
