from abc import ABC, abstractmethod

from match import UserID
from match.modules.matching.application.models.pagination import Pagination
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.domain.swipe_card_id import SwipeCardID


class SwipeGateway(ABC):
    @abstractmethod
    async def find_all(
        self, user_id: UserID, pagination: Pagination
    ) -> tuple[list[SwipeCard], int]: ...
    @abstractmethod
    async def find_by_swiper(
        self, user_id: UserID, pagination: Pagination
    ) -> tuple[list[SwipeCard], int]: ...
    @abstractmethod
    async def find_by_card(
        self, swipe_card_id: SwipeCardID, pagination: Pagination
    ) -> tuple[list[SwipeCard], int]: ...
