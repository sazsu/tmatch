from abc import ABC, abstractmethod

from match import UserID


class RecomendationGateway(ABC):
    @abstractmethod
    async def find_recomendations(self, user_id: UserID, limit: int) -> list[UserID]: ...
