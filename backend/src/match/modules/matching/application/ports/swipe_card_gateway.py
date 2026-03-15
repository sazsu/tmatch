from abc import ABC, abstractmethod

from match.modules.matching.application.models.swipe_card import SwipeCard


class SwipeCardGateway(ABC):
    @abstractmethod
    async def find_random(self) -> SwipeCard | None: ...
