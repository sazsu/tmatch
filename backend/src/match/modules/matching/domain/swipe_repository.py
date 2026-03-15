from abc import ABC, abstractmethod

from match import UserID
from match.modules.matching.domain.swipe_card_id import SwipeCardID
from match.modules.matching.domain.swipe_entity import SwipeEntity
from match.modules.matching.domain.swipe_id import SwipeID


class SwipeRepository(ABC):
    @abstractmethod
    async def add(self, swipe: SwipeEntity) -> None: ...
    @abstractmethod
    async def find_by_id(self, swipe_id: SwipeID) -> SwipeEntity | None: ...
    @abstractmethod
    async def exists_like(self, swiper_id: UserID, card_id: SwipeCardID) -> bool: ...
