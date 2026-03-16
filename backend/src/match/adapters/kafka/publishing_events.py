from dataclasses import dataclass
from datetime import datetime

from match import UserID
from match.modules.matching.domain.swipe_direction import SwipeDirection
from match.modules.matching.domain.swipe_id import SwipeID
from match.modules.transactions.domain.transaction_id import TransactionID


@dataclass(frozen=True, slots=True)
class KafkaSwipeCreated:
    id: SwipeID
    swiper_id: UserID
    swiped_user_id: UserID
    direction: SwipeDirection


@dataclass(frozen=True, slots=True)
class KafkaTransactionCreated:
    id: TransactionID
    user_id: UserID
    party_rk: str
    merchant: str
    category: str
    transaction_rk: str
    merchant_type_code: str
    real_transaction_datetime: datetime


@dataclass(frozen=True, slots=True)
class KafkaUserInterestsChanged:
    id: UserID
    interests: list[str]
