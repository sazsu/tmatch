from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.operators import eq

from match.modules.matching.domain.match_entity import MatchEntity
from match.modules.matching.domain.match_id import MatchID
from match.modules.matching.domain.match_repository import MatchRepository


class SqlMatchRepository(MatchRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, match: MatchEntity) -> None:
        self._session.add(match)

    async def find_by_id(self, match_id: MatchID) -> MatchEntity | None:
        stmt = select(MatchEntity).where(eq(MatchEntity.id, match_id))  # type: ignore
        result = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._load(result) if result else None

    def _load(self, match: MatchEntity) -> MatchEntity:
        object.__setattr__(match, "notifications", [])
        return match
