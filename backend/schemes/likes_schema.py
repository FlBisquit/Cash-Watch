from pydantic import BaseModel


class LikeState(BaseModel):
    likes_count: int
    liked_by_me: bool
