from abc import ABC, abstractmethod

from match import UserID
from match.modules.matching.application.models.swipe_card import SwipeCard


class SwipeCardGateway(ABC):
    @abstractmethod
    async def find_random(self, exclude_user_id: UserID) -> SwipeCard | None: ...
    @abstractmethod
    async def find_many_random(
        self, limit: int, exclude_user_id: UserID
    ) -> list[SwipeCard]: ...
