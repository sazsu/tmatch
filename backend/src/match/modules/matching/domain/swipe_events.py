from dataclasses import dataclass

from match import Notification, UserID
from match.modules.matching.domain.swipe_card_id import SwipeCardID
from match.modules.matching.domain.swipe_direction import SwipeDirection
from match.modules.matching.domain.swipe_id import SwipeID


@dataclass(slots=True, frozen=True)
class SwipeCreated(Notification):
    id: SwipeID
    swiper_id: UserID
    card_id: SwipeCardID
    direction: SwipeDirection
