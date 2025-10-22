# app/auth.py
from fastapi import APIRouter, Depends, HTTPException, status, Header
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from passlib.hash import argon2
from jose import jwt, JWTError
from datetime import datetime, timedelta

from db import get_db
from db.dao import get_user_by_username_or_email, create_user, list_users
from db.models import User, Role

router = APIRouter(prefix="/auth", tags=["auth"])

SECRET = "dev-change-this"
ALGO = "HS256"
ACCESS_MIN = 120

class RegisterIn(BaseModel):
    username: str
    email: EmailStr
    password: str

class LoginIn(BaseModel):
    username_or_email: str
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class MeOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: Role

def make_access_token(user: User):
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_MIN)
    return jwt.encode({"sub": str(user.id), "role": user.role, "exp": expire}, SECRET, algorithm=ALGO)

def get_current_user(authorization: str = Header(...), db: Session = Depends(get_db)) -> User:
    if not authorization.lower().startswith("bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Falta Bearer token")
    token = authorization.split()[1]
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGO])
        user_id = int(payload["sub"])
    except (JWTError, KeyError, ValueError):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido")
    user = db.get(User, user_id)
    if not user or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Usuario inactivo")
    return user

def admin_required(user: User = Depends(get_current_user)) -> User:
    if user.role != Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Solo ADMIN")
    return user

@router.post("/register", response_model=MeOut)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    if get_user_by_username_or_email(db, data.username) or get_user_by_username_or_email(db, data.email):
        raise HTTPException(400, "Usuario o correo ya existe")
    u = create_user(db, data.username, data.email, argon2.hash(data.password), Role.USER)
    return MeOut(id=u.id, username=u.username, email=u.email, role=u.role)

@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    u = get_user_by_username_or_email(db, data.username_or_email)
    if not u or not argon2.verify(data.password, u.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Credenciales inválidas")
    return TokenOut(access_token=make_access_token(u))

@router.post("/guest", response_model=TokenOut)
def guest(db: Session = Depends(get_db)):
    u = get_user_by_username_or_email(db, "invitado1")
    if not u:
        u = create_user(db, "invitado1", "invitado1@example.com", argon2.hash("guest"), Role.GUEST)
    return TokenOut(access_token=make_access_token(u))

@router.get("/me", response_model=MeOut)
def me(user: User = Depends(get_current_user)):
    return MeOut(id=user.id, username=user.username, email=user.email, role=user.role)

# ---- rutas de administración de usuarios ----
users_router = APIRouter(prefix="/users", tags=["users"])

@users_router.get("", dependencies=[Depends(admin_required)])
def users_list(db: Session = Depends(get_db)):
    return list_users(db)

class CreateUserIn(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: Role = Role.USER

@users_router.post("", dependencies=[Depends(admin_required)])
def users_create(data: CreateUserIn, db: Session = Depends(get_db)):
    if get_user_by_username_or_email(db, data.username) or get_user_by_username_or_email(db, data.email):
        raise HTTPException(400, "Usuario o correo ya existe")
    u = create_user(db, data.username, data.email, argon2.hash(data.password), data.role)
    return {"id": u.id, "username": u.username, "email": u.email, "role": u.role}
