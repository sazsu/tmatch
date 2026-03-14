from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql.operators import eq

from match.modules.messaging.domain.message_entity import MessageEntity
from match.modules.messaging.domain.message_id import MessageID
from match.modules.messaging.domain.message_repository import MessageRepository


class SqlMessageRepository(MessageRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, message: MessageEntity) -> None:
        self._session.add(message)

    async def find_by_id(self, id: MessageID) -> MessageEntity | None:
        stmt = select(MessageEntity).where(eq(MessageEntity.id, id))  # type: ignore
        result = (await self._session.execute(stmt)).scalar_one_or_none()
        return result

    async def _load(self, message_entity: MessageEntity) -> MessageEntity:
        object.__setattr__(message_entity, "notifications", [])
        return message_entity
