from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PostCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    content: str = Field(min_length=1)
    image: Optional[str] = None
    is_paid: bool = False
    price: float = Field(default=0, ge=0)


class PostUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    content: str = Field(min_length=1)
    image: Optional[str] = None
    is_paid: bool = False
    price: float = Field(default=0, ge=0)


class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    author_id: int
    author_username: str
    title: str
    content: str
    image: Optional[str] = None
    is_paid: bool
    price: float
    views: int
    created_at: datetime
    is_owner: bool
    author_avatar: Optional[str] = None
    comments_count: int = 0
    likes_count: int = 0
    liked_by_me: bool = False
    is_locked: bool = False