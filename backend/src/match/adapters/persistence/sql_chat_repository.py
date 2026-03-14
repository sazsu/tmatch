from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql.operators import eq

from match.modules.messaging.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.messaging.domain.chat_entity import ChatEntity
from match.modules.messaging.domain.chat_id import ChatID
from match.modules.messaging.domain.chat_repository import ChatRepository


class SqlChatRepository(ChatRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, chat: ChatEntity) -> None:
        self._session.add(chat)
        try:
            await self._session.flush()
        except IntegrityError as e:
            message = f"Chat with id: '{chat.id}' already exists"
            raise ApplicationError(message=message, error_type=ErrorType.ALREADY_EXISTS) from e

    async def find_by_id(self, id: ChatID) -> ChatEntity | None:
        stmt = select(ChatEntity).where(eq(ChatEntity.id, id))  # type: ignore
        result = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._load(result) if result else None

    def _load(self, chat_entity: ChatEntity) -> ChatEntity:
        object.__setattr__(chat_entity, "notifications", [])
        return chat_entity
