from sqlalchemy import (
    Column, Integer, String, Text, Boolean,
    Date, DateTime, ForeignKey, Numeric, UniqueConstraint
)
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.config.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(30), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    avatar = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    birth_date = Column(Date, nullable=True)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False, server_default="0", nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    posts = relationship("Post", back_populates="author")
    comments = relationship("Comment", back_populates="author")



