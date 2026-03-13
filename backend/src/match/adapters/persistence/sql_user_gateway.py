from typing import Any

from sqlalchemy import Row
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql.operators import eq

from match import UserID
from match.adapters.persistence.sql_tables import USERS_TABLE
from match.modules.iam.application.models.filters import UserFilters
from match.modules.iam.application.models.pagination import Pagination
from match.modules.iam.application.models.user import User
from match.modules.iam.application.ports.user_gateway import UserGateway


class SqlUserGateway(UserGateway):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_all(self, pagination: Pagination, filters: UserFilters) -> list[User]:
        stmt = select(USERS_TABLE).offset(pagination.offset).limit(pagination.limit)
        if filters.role:
            stmt = stmt.where(eq(USERS_TABLE.c.role, filters.role))
        if filters.sort == "asc":
            stmt = stmt.order_by(USERS_TABLE.c.created_at.asc())
        if filters.sort == "desc":
            stmt = stmt.order_by(USERS_TABLE.c.created_at.desc())
        result = (await self._session.execute(stmt)).all()
        return [self._load(row) for row in result]

    async def find_by_id(self, id: UserID) -> User | None:
        stmt = select(USERS_TABLE).where(eq(USERS_TABLE.c.id, id))
        result = (await self._session.execute(stmt)).first()
        return self._load(result) if result else None

    def _load(self, row: Row[Any]) -> User:
        return User(
            id=row.id,
            username=row.username,
            role=row.role,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )
