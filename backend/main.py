from datetime import datetime, timedelta
from typing import Optional

import bcrypt
import jwt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from backend.config.database import Base, engine, get_db
from backend.models import Post, User
from backend.schemes.posts_schema import PostCreate, PostUpdate
from backend.schemes.users_schema import UserCreate

SECRET_KEY = "change-this-secret-key"
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60

app = FastAPI()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="login", auto_error=False)
Base.metadata.create_all(bind=engine)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def create_token(user_id: int) -> str:
    data = {
        "sub": str(user_id),
        "exp": datetime.now() + timedelta(minutes=TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def get_current_user(token: str, db: Session):
    try:
        data = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(data["sub"])
    except Exception:
        raise HTTPException(status_code=401, detail="Невалидный токен")

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return user


def get_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    return get_current_user(token, db)


def serialize_post(post: Post, current_user: User) -> dict:
    return {
        "id": post.id,
        "author_id": post.author_id,
        "author_username": post.author.username if post.author else "",
        "title": post.title,
        "content": post.content,
        "image": post.image,
        "is_paid": post.is_paid,
        "price": float(post.price or 0),
        "views": post.views or 0,
        "created_at": post.created_at,
        "is_owner": current_user.id == post.author_id,
    }


@app.post("/register")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(status_code=400, detail="Это имя пользователя уже занято")
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Эта электронная почта уже зарегистрирована")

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
    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(status_code=401, detail="Неверный email или пароль")

    if not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")

    return {
        "access_token": create_token(user.id),
        "token_type": "bearer",
    }


@app.get("/profile")
def profile(user: User = Depends(get_user)):
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
    }


@app.get("/posts")
def list_posts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    posts = db.query(Post).order_by(Post.created_at.desc()).all()
    return [serialize_post(post, current_user) for post in posts]


@app.post("/posts")
def create_post(
    post_data: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    title = post_data.title.strip()
    content = post_data.content.strip()
    if not title or not content:
        raise HTTPException(status_code=400, detail="Заголовок и текст поста обязательны")
    if post_data.is_paid and post_data.price <= 0:
        raise HTTPException(status_code=400, detail="Укажите цену для платного поста")

    post = Post(
        author_id=current_user.id,
        title=title,
        content=content,
        image=(post_data.image.strip() if post_data.image else None),
        is_paid=post_data.is_paid,
        price=post_data.price if post_data.is_paid else 0,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return serialize_post(post, current_user)


@app.put("/posts/{post_id}")
def update_post(
    post_id: int,
    post_data: PostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")
    if post.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Можно редактировать только свои посты")

    title = post_data.title.strip()
    content = post_data.content.strip()
    if not title or not content:
        raise HTTPException(status_code=400, detail="Заголовок и текст поста обязательны")
    if post_data.is_paid and post_data.price <= 0:
        raise HTTPException(status_code=400, detail="Укажите цену для платного поста")

    post.title = title
    post.content = content
    post.image = post_data.image.strip() if post_data.image else None
    post.is_paid = post_data.is_paid
    post.price = post_data.price if post_data.is_paid else 0
    db.commit()
    db.refresh(post)
    return serialize_post(post, current_user)
