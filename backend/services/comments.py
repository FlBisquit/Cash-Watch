from sqlalchemy.orm import Session

from backend.models import Comment, User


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
