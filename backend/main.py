from datetime import datetime, timedelta

import bcrypt
import jwt
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from backend.config.database import Base, engine, get_db
from backend.models import User
from backend.schemes.users_schema import UserCreate

SECRET_KEY = "change-this-secret-key" 
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60

app = FastAPI()
Base.metadata.create_all(bind=engine)


def hash_password(password: str) -> str:
    """
    Хеширует пароль алгоритмом bcrypt со случайной солью.

    Arguments:
        password (str): пароль в открытом виде.

    Returns:
        str: хеш пароля.
    """
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def create_token(user_id: int) -> str:
    """
    Создаёт JWT-токен доступа для пользователя.

    Arguments:
        user_id (int): идентификатор пользователя.

    Returns:
        str: подписанный JWT-токен.
    """
    data = {
        "sub": str(user_id),
        "exp": datetime.now() + timedelta(minutes=TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)


@app.post("/register")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Регистрирует нового пользователя.

    Arguments:
        user_data (UserCreate): имя пользователя, email и пароль.
        db (Session): сессия базы данных.

    Returns:
        dict: access_token и token_type.

    Raises:
        HTTPException: 400, если имя пользователя занято
            или email уже зарегистрирован.
    """
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(status_code=400, detail="Имя пользователя уже занято")
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Адрес электронной почты уже зарегистрирован")

    user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return {"access_token": create_token(user.id), "token_type": "bearer"}

@app.post("/login")
def login():
    ...           