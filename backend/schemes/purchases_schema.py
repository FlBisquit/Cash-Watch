from datetime import datetime

from pydantic import BaseModel


class PurchaseOut(BaseModel):
    id: int
    post_id: int
    post_title: str
    price: float
    purchased_at: datetime
    buyer_id: int
    buyer_username: str
    seller_id: int
    seller_username: str


class PurchaseHistory(BaseModel):
    bought: list[PurchaseOut]
    sold: list[PurchaseOut]
