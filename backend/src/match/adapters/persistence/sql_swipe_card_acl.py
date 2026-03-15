from typing import Any
from uuid import UUID

from sqlalchemy import Row
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql.operators import eq

from match import UserID
from match.adapters.persistence.sql_tables import SWIPE_CARD_TABLE
from match.modules.messaging.application.ports.swipe_card_acl import SwipeCard, SwipeCardACL


class SqlSwipeCardACL(SwipeCardACL):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_by_id(self, card_id: UUID) -> SwipeCard | None:
        stmt = select(SWIPE_CARD_TABLE).where(eq(SWIPE_CARD_TABLE.c.id, card_id))
        result = (await self._session.execute(stmt)).first()
        return self._load(result) if result else None

    def _load(self, row: Row[Any]) -> SwipeCard:
        return SwipeCard(id=row.id, user_id=UserID(row.user_id))
