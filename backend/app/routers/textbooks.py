from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.config import MAX_TEXTBOOK_BYTES, MODEL_RE, llm_settings, write_env
from app.database import get_db
from app.deps import current_user, require_admin, require_class
from app.services.llm import TutorUnavailable, check_connection, clean_api_key
from app.services.question_bank import start_build
from app.services.textbooks import (
    delete_textbook,
    get_textbook,
    list_textbooks,
    public_textbook,
    replace_textbook,
    stored_path,
)

router = APIRouter(tags=["textbooks"])
BOARDS = {"CBSE", "GSEB"}


class LlmIn(BaseModel):
    provider: str
    model: str = Field(min_length=2, max_length=80)
    api_key: str = Field(default="", max_length=300)


def _scope(board: str, standard: int) -> tuple[str, int]:
    board = board.strip().upper()
    if board not in BOARDS or standard not in range(6, 11):
        raise HTTPException(status_code=400, detail="Choose CBSE or GSEB and a standard from 6 to 10.")
    return board, standard


def _llm_public() -> dict:
    settings = llm_settings()
    hint = f"••••{settings['api_key'][-4:]}" if settings["api_key"] else ""
    return {
        "provider": settings["provider"],
        "model": settings["model"],
        "configured": settings["configured"],
        "key_hint": hint,
    }


@router.get("/admin/status")
def admin_status(_admin=Depends(require_admin), db=Depends(get_db)):
    return {"llm": _llm_public(), "textbooks": list_textbooks(db)}


@router.post("/admin/llm")
def save_llm(body: LlmIn, _admin=Depends(require_admin)):
    provider = body.provider.strip().lower()
    model = body.model.strip()
    api_key = clean_api_key(body.api_key)
    stored = llm_settings()
    if provider not in {"groq", "gemini", "openai"}:
        raise HTTPException(status_code=400, detail="Choose Groq, Gemini, or OpenAI.")
    if not MODEL_RE.match(model):
        raise HTTPException(status_code=400, detail="The model name looks invalid.")
    if not api_key:
        if stored["provider"] != provider or not stored["api_key"]:
            raise HTTPException(status_code=400, detail="Paste the API key for this provider.")
        api_key = stored["api_key"]
    if len(api_key) < 10 or any(char in api_key for char in "\n\r"):
        raise HTTPException(status_code=400, detail="The API key is not valid.")
    try:
        check_connection(provider, model, api_key)
    except TutorUnavailable as exc:
        raise HTTPException(status_code=400, detail=exc.detail) from exc
    updates = {"MATHGUIDE_LLM_PROVIDER": provider}
    if provider == "openai":
        updates["OPENAI_API_KEY"] = api_key
        updates["OPENAI_MODEL"] = model
    elif provider == "groq":
        updates["GROQ_API_KEY"] = api_key
        updates["GROQ_MODEL"] = model
    else:
        updates["GEMINI_API_KEY"] = api_key
        updates["GEMINI_MODEL"] = model
    write_env(updates)
    return {"llm": _llm_public()}


@router.post("/admin/textbooks")
def upload_textbook(
    board: str = Form(...),
    standard: int = Form(...),
    file: UploadFile = File(...),
    admin=Depends(require_admin),
    db=Depends(get_db),
):
    board, standard = _scope(board, standard)
    name = (file.filename or "").lower()
    if not name.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Choose a PDF file.")
    data = file.file.read()
    if len(data) > MAX_TEXTBOOK_BYTES:
        raise HTTPException(status_code=400, detail="The textbook PDF must be under 80 MB.")
    if not data.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="That file is not a PDF.")
    original = (file.filename or "textbook.pdf").replace("\\", "/").split("/")[-1]
    try:
        saved = replace_textbook(db, board, standard, original, data, admin["id"])
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return saved


@router.post("/admin/textbooks/{board}/{standard}/build")
def rebuild_questions(board: str, standard: int, _admin=Depends(require_admin), db=Depends(get_db)):
    board, standard = _scope(board, standard)
    book = get_textbook(db, board, standard)
    if book is None:
        raise HTTPException(status_code=404, detail="Upload the textbook before reading its exercises.")
    start_build(book["id"])
    return {"status": "building"}


@router.delete("/admin/textbooks/{board}/{standard}")
def remove_textbook(board: str, standard: int, _admin=Depends(require_admin), db=Depends(get_db)):
    board, standard = _scope(board, standard)
    if not delete_textbook(db, board, standard):
        raise HTTPException(status_code=404, detail="No textbook is uploaded for that class.")
    return {"ok": True}


@router.get("/classes/{class_id}/textbook")
def class_textbook(class_id: int, user=Depends(current_user), db=Depends(get_db)):
    class_row = require_class(db, user["id"], class_id)
    book = get_textbook(db, class_row["board"], int(class_row["standard"]))
    if book is None:
        return {"available": False}
    return public_textbook(book)


@router.get("/classes/{class_id}/textbook/file")
def class_textbook_file(class_id: int, user=Depends(current_user), db=Depends(get_db)):
    class_row = require_class(db, user["id"], class_id)
    book = get_textbook(db, class_row["board"], int(class_row["standard"]))
    if book is None:
        raise HTTPException(status_code=404, detail="No textbook is uploaded for this class.")
    path = stored_path(book["board"], int(book["standard"]))
    if not path.exists():
        raise HTTPException(status_code=404, detail="The textbook file is missing on this computer.")
    return FileResponse(path, media_type="application/pdf", filename=book["original_name"])
