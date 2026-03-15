from sqlalchemy import exists, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.operators import eq

from match import UserID
from match.adapters.persistence.sql_tables import SWIPES_TABLE
from match.modules.matching.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.matching.domain.swipe_card_id import SwipeCardID
from match.modules.matching.domain.swipe_direction import SwipeDirection
from match.modules.matching.domain.swipe_entity import SwipeEntity
from match.modules.matching.domain.swipe_id import SwipeID
from match.modules.matching.domain.swipe_repository import SwipeRepository


class SqlSwipeRepository(SwipeRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, swipe: SwipeEntity) -> None:
        self._session.add(swipe)
        try:
            await self._session.flush()
        except IntegrityError as e:
            message = f"Swipe ({swipe.swiper_id}, {swipe.card_id}) already exists"
            raise ApplicationError(message=message, error_type=ErrorType.ALREADY_EXISTS) from e

    async def find_by_id(self, swipe_id: SwipeID) -> SwipeEntity | None:
        stmt = select(SwipeEntity).where(eq(SwipeEntity.id, swipe_id))  # type: ignore
        result = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._load(result) if result else None

    async def exists_like(self, swiper_id: UserID, card_id: SwipeCardID) -> bool:
        stmt = select(
            exists().where(
                SWIPES_TABLE.c.swiper_id == swiper_id,
                SWIPES_TABLE.c.card_id == card_id,
                SWIPES_TABLE.c.direction == SwipeDirection.LIKE,
            )
        )
        result = await self._session.execute(stmt)
        return bool(result.scalar())

    def _load(self, swipe: SwipeEntity) -> SwipeEntity:
        object.__setattr__(swipe, "notifications", [])
        return swipe
