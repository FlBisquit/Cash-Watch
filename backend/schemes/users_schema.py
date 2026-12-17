from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from backend.schemes.posts_schema import PostOut


class UserCreate(BaseModel):
    username: str
    email: str
    password: str


class UserUpdate(BaseModel):
    username: Optional[str] = Field(default=None, min_length=1, max_length=30)
    description: Optional[str] = Field(default=None, max_length=1000)
    birth_date: Optional[date] = None
    avatar: Optional[str] = Field(default=None, max_length=500)


class UserProfileOut(BaseModel):
    id: int
    username: str
    email: Optional[str] = None
    avatar: Optional[str] = None
    description: Optional[str] = None
    birth_date: Optional[date] = None
    created_at: datetime
    is_self: bool
    posts_count: int
    comments_count: int
    likes_received: int
    posts: list[PostOut]

    model_config = ConfigDict(from_attributes=True)
