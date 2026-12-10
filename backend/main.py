from datetime import datetime, timedelta

import bcrypt
import jwt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session


from backend.config.database import Base, engine, get_db
from backend.models import User
from backend.schemes.users_schema import UserCreate

SECRET_KEY = "change-this-secret-key" 
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60

app = FastAPI()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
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



def verify_password(password: str, password_hash: str) -> bool:
    """
    Проверяет пароль пользователя.

    Arguments:
        password (str): пароль в открытом виде.
        password_hash (str): сохранённый хеш пароля.

    Returns:
        bool: результат проверки пароля.
    """
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def get_current_user(token: str, db: Session):
    """
    Получает пользователя по JWT-токену.

    Arguments:
        token (str): JWT-токен пользователя.
        db (Session): сессия базы данных.

    Returns:
        User: найденный пользователь.

    Raises:
        HTTPException: если токен недействителен
            или пользователь не найден.
    """
    try:
        data = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(data["sub"])
    except:
        raise HTTPException(status_code=401, detail="Недействительный токен")

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return user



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
def login(email: str, password: str, db: Session = Depends(get_db)):
    """
    Выполняет вход пользователя.

    Arguments:
        email (str): электронная почта.
        password (str): пароль пользователя.
        db (Session): сессия базы данных.

    Returns:
        dict: access_token и token_type.

    Raises:
        HTTPException: если данные для входа неправильные.
    """
    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(status_code=401, detail="Неверный email или пароль")

    if not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")

    return {
        "access_token": create_token(user.id),
        "token_type": "bearer"
    }


def get_user(token: str = Depends(oauth2_scheme),
             db: Session = Depends(get_db)):
    """
    Получает текущего пользователя по токену.
    """
    return get_current_user(token, db)


@app.get("/profile")
def profile(user: User = Depends(get_user)):
    """
    Возвращает личный профиль пользователя.

    Arguments:
        user (User): текущий пользователь.

    Returns:
        dict: данные профиля.
    """
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email
    }
