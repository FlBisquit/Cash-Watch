from sqlalchemy.orm import Session

from backend.models import Post, PostPurchase, User


def load_history(db: Session, condition) -> list[dict]:
    rows = (
        db.query(PostPurchase, Post, User)
        .join(Post, Post.id == PostPurchase.post_id)
        .join(User, User.id == PostPurchase.user_id)
        .filter(condition)
        .order_by(PostPurchase.purchased_at.desc(), PostPurchase.id.desc())
        .all()
    )
    return [
        {
            "id": purchase.id,
            "post_id": post.id,
            "post_title": post.title,
            "price": float(purchase.price),
            "purchased_at": purchase.purchased_at,
            "buyer_id": buyer.id,
            "buyer_username": buyer.username,
            "seller_id": post.author_id,
            "seller_username": post.author.username,
        }
        for purchase, post, buyer in rows
    ]
