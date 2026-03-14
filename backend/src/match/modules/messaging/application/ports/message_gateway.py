from abc import ABC, abstractmethod

from match.modules.messaging.application.models.message import Message
from match.modules.messaging.application.models.pagination import Pagination
from match.modules.messaging.domain.chat_id import ChatID


class MessageGateway(ABC):
    @abstractmethod
    async def find_all(self, chat_id: ChatID, pagination: Pagination) -> list[Message]: ...
