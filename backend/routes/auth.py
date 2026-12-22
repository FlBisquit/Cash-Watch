from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.config.database import get_db
from backend.models import User
from backend.schemes.users_schema import UserCreate
from backend.services.auth import create_token, hash_password, verify_password

router = APIRouter()


def normalize_email(email: str) -> str:
    return email.strip().lower()


@router.post("/register")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    username = user_data.username.strip()
    email = normalize_email(user_data.email)

    if not username:
        raise HTTPException(status_code=400, detail="Имя пользователя не может быть пустым")
    if db.query(User).filter(func.lower(User.username) == username.lower()).first():
        raise HTTPException(status_code=400, detail="Это имя пользователя уже занято")
    if db.query(User).filter(func.lower(User.email) == email).first():
        raise HTTPException(status_code=400, detail="Эта электронная почта уже зарегистрирована")

    user = User(
        username=username,
        email=email,
        password_hash=hash_password(user_data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return {"access_token": create_token(user.id), "token_type": "bearer"}


@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(func.lower(User.email) == normalize_email(form_data.username)).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")

    return {
        "access_token": create_token(user.id),
        "token_type": "bearer",
    }
