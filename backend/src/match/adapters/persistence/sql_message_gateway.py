from typing import Any

from sqlalchemy import Row
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql.operators import eq

from match.adapters.persistence.sql_tables import MESSAGES_TABLE
from match.modules.messaging.application.models.message import Message
from match.modules.messaging.application.models.pagination import Pagination
from match.modules.messaging.application.ports.message_gateway import MessageGateway
from match.modules.messaging.domain.chat_id import ChatID


class SqlMessageGateway(MessageGateway):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_all(self, chat_id: ChatID, pagination: Pagination) -> list[Message]:
        stmt = (
            select(MESSAGES_TABLE)
            .where(eq(MESSAGES_TABLE.c.chat_id, chat_id))
            .limit(pagination.limit)
            .offset(pagination.offset)
        )
        result = (await self._session.execute(stmt)).all()
        return [self._load(row) for row in result]

    def _load(self, row: Row[Any]) -> Message:
        return Message(
            id=row.id,
            chat_id=row.chat_id,
            owner_id=row.owner_id,
            content=row.content,
            created_at=row.created_at,
        )
