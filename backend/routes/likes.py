from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.config.database import get_db
from backend.models import Like, User
from backend.schemes.likes_schema import LikeState
from backend.services.auth import get_user
from backend.services.posts import get_post_or_404

router = APIRouter()


@router.post("/posts/{post_id}/like", response_model=LikeState)
def like_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    get_post_or_404(db, post_id)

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
