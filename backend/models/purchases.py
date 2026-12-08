from sqlalchemy import (
    Column, Integer, String, Text, Boolean,
    DateTime, ForeignKey, Numeric, UniqueConstraint
)
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.config.database import Base


class PostPurchase(Base):
    __tablename__ = "post_purchases"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    post_id = Column(Integer, ForeignKey("posts.id"))
    price = Column(Numeric(10, 2), nullable=False)
    purchased_at = Column(DateTime, default=datetime.now)
    __table_args__ = (
        UniqueConstraint("user_id", "post_id"),
    )