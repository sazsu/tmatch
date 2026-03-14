from sqlalchemy.ext.asyncio import AsyncSession

from match.modules.matching.domain import swipe_card_repository
from match.modules.matching.domain.swipe_card_entity import SwipeCardEntity
from match.modules.matching.domain.swipe_card_repository import SwipeCardRepository


class SqlSwipeCardRepository(SwipeCardRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, swipe_card_entity: SwipeCardEntity) -> None:
        self._session.add(swipe_card_repository)
        await self._session.flush()
