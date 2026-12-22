from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from backend.schemes.posts_schema import PostOut

MAX_PASSWORD_BYTES = 72


class UserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=30)
    email: EmailStr
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def check_password_bytes(cls, value: str) -> str:
        if len(value.encode("utf-8")) > MAX_PASSWORD_BYTES:
            raise ValueError("Пароль не может быть длиннее 72 байт")
        return value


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
