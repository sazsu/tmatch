from dataclasses import dataclass

from match import Notification
from match.modules.matching.domain.match_id import MatchID
from match.modules.matching.domain.swipe_card_id import SwipeCardID


@dataclass(slots=True, frozen=True)
class MatchCreated(Notification):
    id: MatchID
    card_id: SwipeCardID
    matched_card_id: SwipeCardID
