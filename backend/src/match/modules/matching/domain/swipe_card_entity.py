from dataclasses import dataclass

from match import DomainEntity, UserID
from match.shared.matching.swipe_card_id import SwipeCardId


@dataclass(kw_only=True)
class SwipeCardEntity(DomainEntity[SwipeCardId]):
    id: SwipeCardId
    user_id: UserID
