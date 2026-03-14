from abc import ABC, abstractmethod

from match.modules.messaging.domain.message_entity import MessageEntity
from match.modules.messaging.domain.message_id import MessageID


class MessageRepository(ABC):
    @abstractmethod
    async def add(self, message: MessageEntity) -> None: ...
    @abstractmethod
    async def find_by_id(self, id: MessageID) -> MessageEntity | None: ...
