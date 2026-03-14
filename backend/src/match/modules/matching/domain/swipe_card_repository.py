from abc import ABC, abstractmethod

from match.modules.matching.domain.swipe_card_entity import SwipeCardEntity


class SwipeCardRepository(ABC):
    @abstractmethod
    async def add(self, swipe_card_entity: SwipeCardEntity) -> None: ...
    @abstractmethod
    async def find_by_id(self, id: int) -> SwipeCardEntity | None: ...
