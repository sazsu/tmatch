from typing import Any

from sqlalchemy import Row, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from match import UserID
from match.adapters.persistence.sql_tables import SWIPE_CARD_TABLE, SWIPES_TABLE
from match.modules.iam.application.ports.image_gateway import ImageGateway
from match.modules.matching.application.models.pagination import Pagination
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.application.ports.swipe_gateway import SwipeGateway
from match.modules.matching.domain.swipe_card_id import SwipeCardID
from match.modules.matching.domain.swipe_direction import SwipeDirection


class SqlSwipeGateway(SwipeGateway):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_all(
        self, user_id: UserID, pagination: Pagination
    ) -> tuple[list[SwipeCard], int]:
        base = (
            select(SWIPE_CARD_TABLE)
            .join(SWIPES_TABLE, SWIPES_TABLE.c.card_id == SWIPE_CARD_TABLE.c.id)
            .where(SWIPES_TABLE.c.swiper_id == user_id)
        )
        total = await self._count(base)
        rows = (
            await self._session.execute(base.limit(pagination.limit).offset(pagination.offset))
        ).all()
        return [self._load(row) for row in rows], total

    async def find_by_swiper(
        self, user_id: UserID, pagination: Pagination
    ) -> tuple[list[SwipeCard], int]:
        base = (
            select(SWIPE_CARD_TABLE)
            .join(SWIPES_TABLE, SWIPES_TABLE.c.card_id == SWIPE_CARD_TABLE.c.id)
            .where(
                SWIPES_TABLE.c.swiper_id == user_id,
                SWIPES_TABLE.c.direction == SwipeDirection.LIKE,
            )
        )
        total = await self._count(base)
        rows = (
            await self._session.execute(base.limit(pagination.limit).offset(pagination.offset))
        ).all()
        return [self._load(row) for row in rows], total

    async def find_by_card(
        self, swipe_card_id: SwipeCardID, pagination: Pagination
    ) -> tuple[list[SwipeCard], int]:
        swiper_card = SWIPE_CARD_TABLE.alias("swiper_card")
        base = (
            select(swiper_card)
            .join(SWIPES_TABLE, SWIPES_TABLE.c.swiper_id == swiper_card.c.user_id)
            .where(
                SWIPES_TABLE.c.card_id == swipe_card_id,
                SWIPES_TABLE.c.direction == SwipeDirection.LIKE,
            )
        )
        total = await self._count(base)
        rows = (
            await self._session.execute(base.limit(pagination.limit).offset(pagination.offset))
        ).all()
        return [self._load(row) for row in rows], total

    async def _count(self, base_stmt: Any) -> int:
        count_stmt = select(func.count()).select_from(base_stmt.subquery())
        return (await self._session.execute(count_stmt)).scalar_one()

    def _load(self, row: Row[Any]) -> SwipeCard:
        return SwipeCard(
            id=row.id,
            age=row.age,
            gender=row.gender,
            user_id=row.user_id,
            logo_url=row.logo_url,
            fullname=row.fullname,
            interests=row.interests,
            city=row.city,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )


class DecoratedSqlSwipeGateway(SwipeGateway):
    def __init__(self, swipe_gateway: SwipeGateway, image_gateway: ImageGateway) -> None:
        self._swipe_gateway = swipe_gateway
        self._image_gateway = image_gateway

    async def find_all(
        self, user_id: UserID, pagination: Pagination
    ) -> tuple[list[SwipeCard], int]:
        cards, total = await self._swipe_gateway.find_all(user_id, pagination)
        return [await self._decorate(card) for card in cards], total

    async def find_by_swiper(
        self, user_id: UserID, pagination: Pagination
    ) -> tuple[list[SwipeCard], int]:
        cards, total = await self._swipe_gateway.find_by_swiper(user_id, pagination)
        return [await self._decorate(card) for card in cards], total

    async def find_by_card(
        self, swipe_card_id: SwipeCardID, pagination: Pagination
    ) -> tuple[list[SwipeCard], int]:
        cards, total = await self._swipe_gateway.find_by_card(swipe_card_id, pagination)
        return [await self._decorate(card) for card in cards], total

    async def _decorate(self, card: SwipeCard) -> SwipeCard:
        if card.logo_url is None:
            return card
        return SwipeCard(
            id=card.id,
            age=card.age,
            gender=card.gender,
            user_id=card.user_id,
            fullname=card.fullname,
            interests=card.interests,
            city=card.city,
            created_at=card.created_at,
            updated_at=card.updated_at,
            logo_url=await self._image_gateway.get_presigned_url(card.logo_url),
        )
