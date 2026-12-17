import uuid
from datetime import date, datetime, timedelta
from pathlib import Path

import bcrypt
import jwt
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.security import OAuth2PasswordBearer
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.config.database import Base, engine, ensure_schema, get_db
from backend.models import Comment, Like, Post, User
from backend.schemes.comments_schema import CommentCreate, CommentOut
from backend.schemes.likes_schema import LikeState
from backend.schemes.posts_schema import PostCreate, PostUpdate
from backend.schemes.users_schema import UserCreate, UserProfileOut, UserUpdate

SECRET_KEY = "change-this-secret-key"
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60

UPLOAD_DIR = Path(__file__).resolve().parent / "static" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
ALLOWED_IMAGE_TYPES = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/gif": ".gif",
    "image/webp": ".webp",
}
MAX_UPLOAD_SIZE = 5 * 1024 * 1024

app = FastAPI()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="login", auto_error=False)

ensure_schema()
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


@app.post("/uploads/image")
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_user),
):
    extension = ALLOWED_IMAGE_TYPES.get(file.content_type)
    if not extension:
        raise HTTPException(
            status_code=400,
            detail="Поддерживаются только PNG, JPEG, GIF и WebP",
        )

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Файл пуст")
    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail="Файл слишком большой (максимум 5 МБ)")

    filename = f"{uuid.uuid4().hex}{extension}"
    (UPLOAD_DIR / filename).write_bytes(content)
    return {"filename": filename}


def load_post_stats(db: Session, user_id: int):
    comment_counts = {
        row.post_id: row.total
        for row in db.query(Comment.post_id, func.count(Comment.id).label("total"))
        .group_by(Comment.post_id)
        .all()
    }
    like_counts = {
        row.post_id: row.total
        for row in db.query(Like.post_id, func.count(Like.id).label("total"))
        .group_by(Like.post_id)
        .all()
    }
    liked_post_ids = {
        row.post_id
        for row in db.query(Like.post_id).filter(Like.user_id == user_id).all()
    }
    return comment_counts, like_counts, liked_post_ids


def serialize_post(post: Post, current_user: User, db: Session, stats=None) -> dict:
    if stats is None:
        stats = load_post_stats(db, current_user.id)
    comment_counts, like_counts, liked_post_ids = stats

    return {
        "id": post.id,
        "author_id": post.author_id,
        "author_username": post.author.username if post.author else "",
        "author_avatar": post.author.avatar if post.author else None,
        "title": post.title,
        "content": post.content,
        "image": post.image,
        "is_paid": post.is_paid,
        "price": float(post.price or 0),
        "views": post.views or 0,
        "created_at": post.created_at,
        "is_owner": current_user.id == post.author_id,
        "comments_count": comment_counts.get(post.id, 0),
        "likes_count": like_counts.get(post.id, 0),
        "liked_by_me": post.id in liked_post_ids,
    }


def find_root_comment(db: Session, comment: Comment) -> Comment:
    """Поднимается до первого комментария в ветке, чтобы не делать лесенку вложенности."""
    seen = set()
    while comment.parent_id is not None and comment.id not in seen:
        seen.add(comment.id)
        parent = db.query(Comment).filter(Comment.id == comment.parent_id).first()
        if not parent:
            break
        comment = parent
    return comment


def serialize_comment(comment: Comment, current_user: User) -> dict:
    return {
        "id": comment.id,
        "post_id": comment.post_id,
        "author_id": comment.author_id,
        "author_username": comment.author.username if comment.author else "",
        "author_avatar": comment.author.avatar if comment.author else None,
        "content": comment.content,
        "created_at": comment.created_at,
        "is_owner": current_user.id == comment.author_id,
        "parent_id": comment.parent_id,
        "replies": [],
    }


def serialize_profile(user: User, current_user: User, db: Session) -> dict:
    is_self = user.id == current_user.id
    posts = (
        db.query(Post)
        .filter(Post.author_id == user.id)
        .order_by(Post.created_at.desc(), Post.id.desc())
        .all()
    )
    stats = load_post_stats(db, current_user.id)
    _, like_counts, _ = stats
    comments_count = (
        db.query(func.count(Comment.id))
        .filter(Comment.author_id == user.id)
        .scalar()
        or 0
    )

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email if is_self else None,
        "avatar": user.avatar,
        "description": user.description,
        "birth_date": user.birth_date,
        "created_at": user.created_at,
        "is_self": is_self,
        "posts_count": len(posts),
        "comments_count": comments_count,
        "likes_received": sum(like_counts.get(post.id, 0) for post in posts),
        "posts": [serialize_post(post, current_user, db, stats) for post in posts],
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


@app.get("/profile", response_model=UserProfileOut)
def profile(db: Session = Depends(get_db), user: User = Depends(get_user)):
    return serialize_profile(user, user, db)


@app.put("/profile", response_model=UserProfileOut)
def update_profile(
    profile_data: UserUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_user),
):
    provided = profile_data.model_fields_set

    if "username" in provided:
        username = (profile_data.username or "").strip()
        if not username:
            raise HTTPException(status_code=400, detail="Имя пользователя не может быть пустым")
        if db.query(User).filter(User.username == username, User.id != user.id).first():
            raise HTTPException(status_code=400, detail="Это имя пользователя уже занято")
        user.username = username

    if "description" in provided:
        user.description = (profile_data.description or "").strip() or None

    if "birth_date" in provided:
        if profile_data.birth_date is not None and profile_data.birth_date > date.today():
            raise HTTPException(status_code=400, detail="Дата рождения не может быть в будущем")
        user.birth_date = profile_data.birth_date

    if "avatar" in provided:
        user.avatar = (profile_data.avatar or "").strip() or None

    db.commit()
    db.refresh(user)
    return serialize_profile(user, user, db)


@app.get("/users/{user_id}/profile", response_model=UserProfileOut)
def user_profile(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return serialize_profile(user, current_user, db)


@app.get("/posts")
def list_posts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    posts = db.query(Post).order_by(Post.created_at.desc(), Post.id.desc()).all()
    stats = load_post_stats(db, current_user.id)
    return [serialize_post(post, current_user, db, stats) for post in posts]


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
    return serialize_post(post, current_user, db)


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
    return serialize_post(post, current_user, db)


@app.get("/posts/{post_id}/comments", response_model=list[CommentOut])
def list_comments(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    if not db.query(Post).filter(Post.id == post_id).first():
        raise HTTPException(status_code=404, detail="Пост не найден")

    comments = (
        db.query(Comment)
        .filter(Comment.post_id == post_id)
        .order_by(Comment.created_at.asc(), Comment.id.asc())
        .all()
    )
    nodes = {comment.id: serialize_comment(comment, current_user) for comment in comments}
    roots = []
    for comment in comments:
        node = nodes[comment.id]
        parent = nodes.get(comment.parent_id)
        if parent is not None:
            parent["replies"].append(node)
        else:
            roots.append(node)
    return roots


@app.post("/posts/{post_id}/comments", response_model=CommentOut)
def add_comment(
    post_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    if not db.query(Post).filter(Post.id == post_id).first():
        raise HTTPException(status_code=404, detail="Пост не найден")

    content = comment_data.content.strip()
    if not content:
        raise HTTPException(status_code=400, detail="Комментарий не может быть пустым")

    parent_id = None
    if comment_data.parent_id is not None:
        parent = db.query(Comment).filter(Comment.id == comment_data.parent_id).first()
        if not parent or parent.post_id != post_id:
            raise HTTPException(
                status_code=400,
                detail="Нельзя ответить на комментарий из другого поста",
            )
        parent_id = find_root_comment(db, parent).id

    comment = Comment(
        post_id=post_id,
        author_id=current_user.id,
        content=content,
        parent_id=parent_id,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return serialize_comment(comment, current_user)


@app.delete("/comments/{comment_id}")
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Комментарий не найден")

    post = db.query(Post).filter(Post.id == comment.post_id).first()
    can_delete = comment.author_id == current_user.id or (
        post is not None and post.author_id == current_user.id
    )
    if not can_delete:
        raise HTTPException(status_code=403, detail="Можно удалить только свой комментарий")

    db.query(Comment).filter(Comment.parent_id == comment_id).update(
        {Comment.parent_id: None}, synchronize_session=False
    )
    db.delete(comment)
    db.commit()
    return {"ok": True}


@app.post("/posts/{post_id}/like", response_model=LikeState)
def like_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    if not db.query(Post).filter(Post.id == post_id).first():
        raise HTTPException(status_code=404, detail="Пост не найден")

    existing = (
        db.query(Like)
        .filter(Like.user_id == current_user.id, Like.post_id == post_id)
        .first()
    )
    if not existing:
        db.add(Like(user_id=current_user.id, post_id=post_id))
        db.commit()

    likes_count = (
        db.query(func.count(Like.id)).filter(Like.post_id == post_id).scalar() or 0
    )
    return {"likes_count": likes_count, "liked_by_me": True}


# Раздаём загруженные файлы после API-роутов, иначе mount перехватит /uploads/image.
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
