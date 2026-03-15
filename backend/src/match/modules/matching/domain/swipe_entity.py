from dataclasses import dataclass, field
from uuid import uuid4

from match import DomainEntity, UserID
from match.modules.matching.domain.swipe_card_id import SwipeCardID
from match.modules.matching.domain.swipe_direction import SwipeDirection
from match.modules.matching.domain.swipe_events import SwipeCreated
from match.modules.matching.domain.swipe_id import SwipeID


@dataclass(kw_only=True)
class SwipeEntity(DomainEntity[SwipeID]):
    id: SwipeID = field(default_factory=lambda: SwipeID(uuid4()))
    swiper_id: UserID
    card_id: SwipeCardID
    direction: SwipeDirection

    @staticmethod
    def create(
        swiper_id: UserID, card_id: SwipeCardID, direction: SwipeDirection
    ) -> "SwipeEntity":
        swipe = SwipeEntity(swiper_id=swiper_id, card_id=card_id, direction=direction)
        event = SwipeCreated(
            id=swipe.id, swiper_id=swiper_id, card_id=card_id, direction=direction
        )
        swipe.add_notification(event=event)
        return swipe
