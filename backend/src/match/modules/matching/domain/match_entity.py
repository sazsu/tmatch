from dataclasses import dataclass, field
from uuid import uuid4

from match import DomainEntity
from match.modules.matching.domain.match_events import MatchCreated
from match.modules.matching.domain.match_id import MatchID
from match.modules.matching.domain.swipe_card_id import SwipeCardID


@dataclass(kw_only=True)
class MatchEntity(DomainEntity[MatchID]):
    id: MatchID = field(default_factory=lambda: MatchID(uuid4()))
    card_id: SwipeCardID
    matched_card_id: SwipeCardID

    @staticmethod
    def create(card_id: SwipeCardID, matched_card_id: SwipeCardID) -> "MatchEntity":
        match = MatchEntity(card_id=card_id, matched_card_id=matched_card_id)
        event = MatchCreated(id=match.id, card_id=card_id, matched_card_id=matched_card_id)
        match.add_notification(event=event)
        return match
