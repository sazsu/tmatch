from abc import ABC, abstractmethod

from match import UserID
from match.modules.moderation.application.models.user import User


class UserGateway(ABC):
    @abstractmethod
    async def find_by_id(self, user_id: UserID) -> User | None: ...
