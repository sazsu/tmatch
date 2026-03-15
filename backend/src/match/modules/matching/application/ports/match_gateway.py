from abc import ABC, abstractmethod

from match import UserID
from match.modules.matching.application.models.pagination import Pagination
from match.modules.matching.application.models.swipe_card import SwipeCard


class MatchGateway(ABC):
    @abstractmethod
    async def find_all(
        self, user_id: UserID, pagination: Pagination
    ) -> tuple[list[SwipeCard], int]: ...
