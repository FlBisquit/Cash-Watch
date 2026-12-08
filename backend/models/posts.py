from sqlalchemy import (
    Column, Integer, String, Text, Boolean,
    DateTime, ForeignKey, Numeric, UniqueConstraint
)
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.config.database import Base


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    author_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String(150), nullable=False)
    content = Column(Text, nullable=False)
    image = Column(String, nullable=True)
    is_paid = Column(Boolean, default=False)
    price = Column(Numeric(10, 2), default=0)
    views = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)
    author = relationship("User", back_populates="posts")
    comments = relationship("Comment", back_populates="post")
