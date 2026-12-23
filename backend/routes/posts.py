from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.config.database import get_db
from backend.models import Comment, Like, Post, PostPurchase, User
from backend.schemes.posts_schema import PostCreate, PostUpdate
from backend.services.auth import get_user
from backend.services.posts import (
    check_post_data,
    get_post_or_404,
    load_post_stats,
    serialize_post,
)

router = APIRouter()


@router.get("/posts")
def list_posts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    posts = db.query(Post).order_by(Post.created_at.desc(), Post.id.desc()).all()
    stats = load_post_stats(db, current_user.id)
    return [serialize_post(post, current_user, db, stats) for post in posts]


@router.post("/posts/{post_id}/view")
def view_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    post = get_post_or_404(db, post_id)
    post.views = (post.views or 0) + 1
    db.commit()
    db.refresh(post)
    return {"views": post.views}


@router.post("/posts")
def create_post(
    post_data: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    title, content = check_post_data(post_data)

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


@router.put("/posts/{post_id}")
def update_post(
    post_id: int,
    post_data: PostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    post = get_post_or_404(db, post_id)
    if post.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Можно редактировать только свои посты")

    has_purchases = (
        db.query(PostPurchase.id).filter(PostPurchase.post_id == post.id).first() is not None
    )
    if has_purchases and not post_data.is_paid:
        raise HTTPException(
            status_code=400,
            detail="Нельзя сделать бесплатным пост, который уже купили",
        )

    title, content = check_post_data(post_data)

    post.title = title
    post.content = content
    post.image = post_data.image.strip() if post_data.image else None
    post.is_paid = post_data.is_paid
    post.price = post_data.price if post_data.is_paid else 0
    db.commit()
    db.refresh(post)
    return serialize_post(post, current_user, db)


@router.delete("/posts/{post_id}")
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    post = get_post_or_404(db, post_id)
    if post.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Можно удалять только свои посты")

    db.query(Comment).filter(Comment.post_id == post.id).delete(synchronize_session=False)
    db.query(Like).filter(Like.post_id == post.id).delete(synchronize_session=False)
    db.query(PostPurchase).filter(PostPurchase.post_id == post.id).delete(
        synchronize_session=False
    )
    db.delete(post)
    db.commit()
    return {"ok": True}
