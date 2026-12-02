import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.auth import create_token, hash_password, verify_password
from app.database import as_dict, get_db
from app.deps import current_user

router = APIRouter(prefix="/auth", tags=["auth"])
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class SignupIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: str = Field(min_length=5, max_length=120)
    password: str = Field(min_length=6, max_length=100)


class LoginIn(BaseModel):
    email: str
    password: str


def _public_user(row) -> dict:
    data = as_dict(row)
    data.pop("password_hash", None)
    return data


@router.post("/signup")
def signup(body: SignupIn, db=Depends(get_db)):
    name = body.name.strip()
    email = body.email.strip().lower()
    if not EMAIL_RE.match(email):
        raise HTTPException(status_code=400, detail="Enter a valid email address.")
    if len(name) < 2:
        raise HTTPException(status_code=400, detail="Name should be at least 2 characters.")
    taken = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
    if taken:
        raise HTTPException(status_code=409, detail="An account with that email already exists.")
    cur = db.execute(
        "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, 'student')",
        (name, email, hash_password(body.password)),
    )
    user = db.execute(
        "SELECT id, name, email, role, created_at FROM users WHERE id = ?",
        (cur.lastrowid,),
    ).fetchone()
    return {"access_token": create_token(user["id"]), "user": _public_user(user)}


@router.post("/login")
def login(body: LoginIn, db=Depends(get_db)):
    email = body.email.strip().lower()
    user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if user is None or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Email or password is incorrect.")
    return {"access_token": create_token(user["id"]), "user": _public_user(user)}


@router.get("/me")
def me(user=Depends(current_user)):
    return _public_user(user)
