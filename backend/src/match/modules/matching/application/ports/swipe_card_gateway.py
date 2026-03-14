from abc import ABC, abstractmethod

from match import UserID
from match.modules.matching.application.models.swipe_card import SwipeCard


class SwipeCardGateway(ABC):
    @abstractmethod
    async def get_by_user_ids(self, user_ids: list[UserID]) -> list[SwipeCard]: ...
