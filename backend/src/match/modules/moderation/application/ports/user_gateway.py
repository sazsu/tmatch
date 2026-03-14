from abc import ABC

from match import UserID
from match.modules.moderation.application.models.user import User


class UserGateway(ABC):
    async def find_by_id(self, user_id: UserID) -> User | None: ...
