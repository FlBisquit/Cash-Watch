from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=1000)
    parent_id: Optional[int] = None


class CommentOut(BaseModel):
    id: int
    post_id: int
    author_id: int
    author_username: str
    author_avatar: Optional[str] = None
    content: str
    created_at: datetime
    is_owner: bool
    parent_id: Optional[int] = None
    replies: list[CommentOut] = Field(default_factory=list)
