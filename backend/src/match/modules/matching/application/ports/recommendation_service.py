from abc import ABC, abstractmethod

from match import UserID


class RecommendationService(ABC):
    @abstractmethod
    async def get_recommended_user_ids(
        self, for_user_id: UserID, limit: int
    ) -> list[UserID]: ...
