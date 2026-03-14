from dataclasses import dataclass, field
from uuid import uuid4

from match import DomainEntity, UserGender, UserID
from match.modules.matching.domain.swipe_card_events import SwipeCardCreated
from match.modules.matching.domain.swipe_card_id import SwipeCardID


@dataclass(kw_only=True)
class SwipeCardEntity(DomainEntity[SwipeCardID]):
    id: SwipeCardID = field(default_factory=lambda: SwipeCardID(uuid4()))
    user_id: UserID
    gender: UserGender | None = field(default=None)
    age: int | None = field(default=None)
    logo_url: str | None = field(default=None)
    fullname: str | None = field(default=None)
    interests: list[str] = field(default_factory=list)
    city: str | None = field(default=None)

    @staticmethod
    def create(
        user_id: UserID,
        gender: UserGender | None = None,
        age: int | None = None,
        logo_url: str | None = None,
        fullname: str | None = None,
        interests: list[str] | None = None,
        city: str | None = None,
    ) -> "SwipeCardEntity":
        swipe_card = SwipeCardEntity(
            age=age,
            gender=gender,
            user_id=user_id,
            logo_url=logo_url,
            fullname=fullname,
            interests=interests or [],
            city=city,
        )
        event = SwipeCardCreated(
            id=swipe_card.id,
            age=age,
            gender=gender,
            user_id=user_id,
            logo_url=logo_url,
            fullname=fullname,
            interests=interests or [],
            city=city,
        )
        swipe_card.add_notification(event=event)
        return swipe_card
