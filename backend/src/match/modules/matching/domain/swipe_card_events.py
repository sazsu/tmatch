from dataclasses import dataclass

from match import Notification, UserGender, UserID
from match.modules.matching.domain.swipe_card_id import SwipeCardID


@dataclass(slots=True, frozen=True)
class SwipeCardCreated(Notification):
    id: SwipeCardID
    user_id: UserID
    gender: UserGender | None
    age: int | None
    logo_url: str | None
    fullname: str | None
    interests: list[str]
    city: str | None
