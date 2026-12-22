from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models import Comment, Post, User
from backend.services.posts import load_post_stats, serialize_post


def serialize_profile(user: User, current_user: User, db: Session) -> dict:
    is_self = user.id == current_user.id
    posts = (
        db.query(Post)
        .filter(Post.author_id == user.id)
        .order_by(Post.created_at.desc(), Post.id.desc())
        .all()
    )
    stats = load_post_stats(db, current_user.id)
    like_counts = stats[1]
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
