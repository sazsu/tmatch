from dataclasses import dataclass
from datetime import datetime

from match import UserGender, UserID
from match.modules.matching.domain.swipe_card_id import SwipeCardID


@dataclass(frozen=True, slots=True)
class SwipeCard:
    id: SwipeCardID
    user_id: UserID
    gender: UserGender | None
    age: int | None
    logo_url: str | None
    fullname: str | None
    interests: list[str]
    city: str | None
    created_at: datetime
    updated_at: datetime
