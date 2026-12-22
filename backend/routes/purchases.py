from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.config.database import get_db
from backend.models import Post, PostPurchase, User
from backend.schemes.purchases_schema import PurchaseHistory
from backend.services.auth import get_user
from backend.services.posts import get_post_or_404, serialize_post
from backend.services.purchases import load_history

router = APIRouter()


@router.post("/posts/{post_id}/buy")
def buy_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    post = get_post_or_404(db, post_id)
    if not post.is_paid:
        raise HTTPException(status_code=400, detail="Этот пост бесплатный")
    if post.author_id == current_user.id:
        raise HTTPException(status_code=400, detail="Нельзя купить свой пост")

    db.add(PostPurchase(user_id=current_user.id, post_id=post.id, price=post.price))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Пост уже куплен")

    return serialize_post(post, current_user, db)


@router.get("/purchases", response_model=PurchaseHistory)
def purchase_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    return {
        "bought": load_history(db, PostPurchase.user_id == current_user.id),
        "sold": load_history(db, Post.author_id == current_user.id),
    }
