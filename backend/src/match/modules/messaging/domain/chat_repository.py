from abc import ABC, abstractmethod

from match.modules.messaging.domain.chat_entity import ChatEntity
from match.modules.messaging.domain.chat_id import ChatID


class ChatRepository(ABC):
    @abstractmethod
    async def add(self, chat: ChatEntity) -> None: ...
    @abstractmethod
    async def find_by_id(self, id: ChatID) -> ChatEntity | None: ...
