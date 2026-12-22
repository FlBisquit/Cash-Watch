from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.config.database import get_db
from backend.models import Comment, Post, User
from backend.schemes.comments_schema import CommentCreate, CommentOut
from backend.services.auth import get_user
from backend.services.comments import find_root_comment, serialize_comment
from backend.services.posts import get_post_or_404

router = APIRouter()


@router.get("/posts/{post_id}/comments", response_model=list[CommentOut])
def list_comments(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    get_post_or_404(db, post_id)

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


@router.post("/posts/{post_id}/comments", response_model=CommentOut)
def add_comment(
    post_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    get_post_or_404(db, post_id)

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


@router.delete("/comments/{comment_id}")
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
