from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql.operators import eq

from match import UserID
from match.modules.matching.domain.swipe_card_entity import SwipeCardEntity
from match.modules.matching.domain.swipe_card_id import SwipeCardID
from match.modules.matching.domain.swipe_card_repository import SwipeCardRepository


class SqlSwipeCardRepository(SwipeCardRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, swipe_card_entity: SwipeCardEntity) -> None:
        self._session.add(swipe_card_entity)

    async def find_by_id(self, id: SwipeCardID) -> SwipeCardEntity | None:
        stmt = select(SwipeCardEntity).where(eq(SwipeCardEntity.id, id))  # type: ignore
        result = (await self._session.execute(stmt)).scalar_one_or_none()
        return result

    async def find_by_user_id(self, user_id: UserID) -> SwipeCardEntity | None:
        stmt = select(SwipeCardEntity).where(eq(SwipeCardEntity.user_id, user_id))  # type: ignore
        result = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._load(result) if result else None

    def _load(self, swipe_card_entity: SwipeCardEntity) -> SwipeCardEntity:
        object.__setattr__(swipe_card_entity, "notifications", [])
        return swipe_card_entity
