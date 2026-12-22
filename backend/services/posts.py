from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models import Comment, Like, Post, PostPurchase, User


def get_post_or_404(db: Session, post_id: int) -> Post:
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")
    return post


def check_post_data(post_data) -> tuple[str, str]:
    title = post_data.title.strip()
    content = post_data.content.strip()
    if not title or not content:
        raise HTTPException(status_code=400, detail="Заголовок и текст поста обязательны")
    if post_data.is_paid and post_data.price <= 0:
        raise HTTPException(status_code=400, detail="Укажите цену для платного поста")
    return title, content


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
    bought_post_ids = {
        row.post_id
        for row in db.query(PostPurchase.post_id).filter(PostPurchase.user_id == user_id).all()
    }
    return comment_counts, like_counts, liked_post_ids, bought_post_ids


def serialize_post(post: Post, current_user: User, db: Session, stats=None) -> dict:
    if stats is None:
        stats = load_post_stats(db, current_user.id)
    comment_counts, like_counts, liked_post_ids, bought_post_ids = stats

    is_owner = current_user.id == post.author_id
    is_locked = bool(
        post.is_paid
        and not is_owner
        and not current_user.is_admin
        and post.id not in bought_post_ids
    )

    return {
        "id": post.id,
        "author_id": post.author_id,
        "author_username": post.author.username if post.author else "",
        "author_avatar": post.author.avatar if post.author else None,
        "title": post.title,
        "content": "" if is_locked else post.content,
        "image": None if is_locked else post.image,
        "is_paid": post.is_paid,
        "is_locked": is_locked,
        "price": float(post.price or 0),
        "views": post.views or 0,
        "created_at": post.created_at,
        "is_owner": is_owner,
        "comments_count": comment_counts.get(post.id, 0),
        "likes_count": like_counts.get(post.id, 0),
        "liked_by_me": post.id in liked_post_ids,
    }
