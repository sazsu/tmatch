from dataclasses import dataclass, field
from uuid import uuid4

from match import DomainEntity, SwipeCardID, UserID


@dataclass(kw_only=True)
class SwipeCardEntity(DomainEntity[SwipeCardID]):
    id: SwipeCardID = field(default_factory=lambda: SwipeCardID(uuid4()))
    user_id: UserID
    logo_url: str | None = field(default=None)
    fullname: str | None = field(default=None)
    interests: list[str] = field(default_factory=list)

    @staticmethod
    def create(
        user_id: UserID,
        logo_url: str | None = None,
        fullname: str | None = None,
        interests: list[str] | None = None,
    ) -> "SwipeCardEntity":
        swipe_card = SwipeCardEntity(
            user_id=user_id,
            logo_url=logo_url,
            fullname=fullname,
            interests=interests or [],
        )
        return swipe_card
