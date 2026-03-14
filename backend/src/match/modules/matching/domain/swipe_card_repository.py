from abc import ABC

from match.modules.matching.domain.swipe_card_entity import SwipeCardEntity


class SwipeCardRepository(ABC):
    async def add(self, swipe_card_entity: SwipeCardEntity) -> None: ...
