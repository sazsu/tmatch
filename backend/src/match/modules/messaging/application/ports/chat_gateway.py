from abc import ABC, abstractmethod

from match import UserID
from match.modules.messaging.application.models.chat import Chat
from match.modules.messaging.application.models.pagination import Pagination


class ChatGateway(ABC):
    @abstractmethod
    async def find_all(self, user_id: UserID, pagination: Pagination) -> list[Chat]: ...
