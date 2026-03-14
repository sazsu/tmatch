from typing import Any

from sqlalchemy import Row
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql.operators import eq

from match import UserID
from match.adapters.persistence.sql_tables import CHATS_TABLE
from match.modules.messaging.application.models.chat import Chat
from match.modules.messaging.application.models.pagination import Pagination
from match.modules.messaging.application.ports.chat_gateway import ChatGateway


class SqlChatGateway(ChatGateway):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_all(self, user_id: UserID, pagination: Pagination) -> list[Chat]:
        stmt = (
            select(CHATS_TABLE)
            .where(
                eq(CHATS_TABLE.c.chat_owner, user_id) | eq(CHATS_TABLE.c.chat_member, user_id)
            )
            .limit(pagination.limit)
            .offset(pagination.offset)
        )
        result = (await self._session.execute(stmt)).all()
        return [self._load(row) for row in result]

    def _load(self, row: Row[Any]) -> Chat:
        return Chat(
            id=row.id,
            chat_owner=row.chat_owner,
            chat_member=row.chat_member,
            created_at=row.created_at,
        )
