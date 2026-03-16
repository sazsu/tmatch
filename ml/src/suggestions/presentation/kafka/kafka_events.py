from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel

from suggestions import UserID


class SwipeDirection(str, Enum):
    LIKE = "like"
    DISLIKE = "dislike"
    SKIP = "skip"


class SwipeCreated(BaseModel):
    id: UUID
    swiper_id: UserID
    swiped_user_id: UserID
    direction: SwipeDirection


class TransactionCreated(BaseModel):
    id: UUID
    user_id: UserID
    party_rk: str
    merchant: str
    category: str
    transaction_rk: str
    merchant_type_code: str
    real_transaction_datetime: datetime


class UserInterestsChanged(BaseModel):
    id: UserID
    interests: list[str]
