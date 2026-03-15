from typing import Any

from sqlalchemy import Row
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql.operators import eq

from match import UserID
from match.adapters.persistence.sql_tables import USERS_TABLE
from match.modules.moderation.application.ports.user_acl import User, UserACL


class SqlUserACL(UserACL):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_by_id(self, id: UserID) -> User | None:
        stmt = select(USERS_TABLE).where(eq(USERS_TABLE.c.id, id))
        result = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._load(result) if result else None

    def _load(self, row: Row[Any]) -> User:
        return User(id=row.id)
