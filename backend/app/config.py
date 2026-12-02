import os
import re
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = BACKEND_ROOT / "data"
DB_PATH = DATA_DIR / "mathguide.db"
UPLOAD_DIR = DATA_DIR / "uploads"
TEXTBOOK_DIR = DATA_DIR / "textbooks"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"
ENV_PATH = BACKEND_ROOT / ".env"

JWT_SECRET = "mathguide-local-dev-secret"
JWT_ALGORITHM = "HS256"
JWT_HOURS = 24 * 7
PBKDF2_ITERATIONS = 120_000
MAX_PDF_BYTES = 15 * 1024 * 1024
MAX_TEXTBOOK_BYTES = 80 * 1024 * 1024

ADMIN_EMAIL = "admin@mathguide.local"
ADMIN_PASSWORD = "admin123"
ADMIN_NAME = "MathGuide Admin"

MODEL_RE = re.compile(r"^[A-Za-z0-9._:/-]{2,80}$")


def load_env() -> None:
    if not ENV_PATH.exists():
        return
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def llm_settings() -> dict:
    provider = os.environ.get("MATHGUIDE_LLM_PROVIDER", "groq").strip().lower()
    if provider not in {"groq", "gemini", "openai"}:
        provider = "groq"
    if provider == "openai":
        key = os.environ.get("OPENAI_API_KEY", "").strip()
        model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
    elif provider == "gemini":
        key = os.environ.get("GEMINI_API_KEY", "").strip()
        model = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash").strip() or "gemini-3.8-flash"
    else:
        key = os.environ.get("GROQ_API_KEY", "").strip()
        model = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b").strip() or "openai/gpt-oss-120b"
    return {
        "provider": provider,
        "api_key": key,
        "model": model,
        "configured": bool(key),
    }


def write_env(updates: dict[str, str]) -> None:
    lines = ENV_PATH.read_text(encoding="utf-8").splitlines() if ENV_PATH.exists() else []
    seen: set[str] = set()
    rewritten: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            rewritten.append(line)
            continue
        key = stripped.split("=", 1)[0].strip()
        if key in updates:
            rewritten.append(f"{key}={updates[key]}")
            seen.add(key)
        else:
            rewritten.append(line)
    for key, value in updates.items():
        if key not in seen:
            rewritten.append(f"{key}={value}")
    ENV_PATH.write_text("\n".join(rewritten) + "\n", encoding="utf-8")
    os.chmod(ENV_PATH, 0o600)
    os.environ.update(updates)


load_env()
