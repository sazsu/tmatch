from abc import ABC, abstractmethod

from match import UserID
from match.modules.matching.domain.swipe_card_entity import SwipeCardEntity
from match.modules.matching.domain.swipe_card_id import SwipeCardID


class SwipeCardRepository(ABC):
    @abstractmethod
    async def add(self, swipe_card_entity: SwipeCardEntity) -> None: ...
    @abstractmethod
    async def find_by_id(self, id: SwipeCardID) -> SwipeCardEntity | None: ...
    @abstractmethod
    async def find_by_user_id(self, user_id: UserID) -> SwipeCardEntity | None: ...
