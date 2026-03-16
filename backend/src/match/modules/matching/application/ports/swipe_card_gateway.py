from abc import ABC, abstractmethod

from match import UserID
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.domain.swipe_card_id import SwipeCardID


class SwipeCardGateway(ABC):
    @abstractmethod
    async def find_by_id(self, id: SwipeCardID) -> SwipeCard | None: ...
    @abstractmethod
    async def find_random(self, exclude_user_id: UserID) -> SwipeCard | None: ...
    @abstractmethod
    async def find_by_user_ids(self, user_ids: list[UserID]) -> list[SwipeCard]: ...
