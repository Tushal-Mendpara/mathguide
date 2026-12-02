from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routers import auth, chapters, classes, questions, textbooks, tutor
from app.services.question_bank import reset_stuck_builds
from app.services.seed import ensure_admin, seed_if_empty, sync_book_chapters


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    seed_if_empty()
    sync_book_chapters()
    ensure_admin()
    reset_stuck_builds()
    yield


app = FastAPI(title="MathGuide", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(classes.router, prefix="/api")
app.include_router(chapters.router, prefix="/api")
app.include_router(tutor.router, prefix="/api")
app.include_router(questions.router, prefix="/api")
app.include_router(textbooks.router, prefix="/api")


@app.get("/api/health")
def health():
    return {"ok": True, "app": "MathGuide"}
