from typing import Any

from sqlalchemy import Row, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from match import UserID
from match.adapters.persistence.sql_tables import SWIPE_CARD_TABLE
from match.modules.iam.application.ports.image_gateway import ImageGateway
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.application.ports.swipe_card_gateway import SwipeCardGateway
from match.modules.matching.domain.swipe_card_id import SwipeCardID


class SqlSwipeCardGateway(SwipeCardGateway):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_random(self, exclude_user_id: UserID) -> SwipeCard | None:
        stmt = (
            select(SWIPE_CARD_TABLE)
            .where(SWIPE_CARD_TABLE.c.user_id != exclude_user_id)
            .order_by(func.random())
            .limit(1)
        )
        result = (await self._session.execute(stmt)).first()
        return self._load(result) if result else None

    async def find_by_id(self, id: SwipeCardID) -> SwipeCard | None:
        stmt = select(SWIPE_CARD_TABLE).where(SWIPE_CARD_TABLE.c.id == id)
        result = (await self._session.execute(stmt)).first()
        return self._load(result) if result else None

    async def find_by_user_ids(self, user_ids: list[UserID]) -> list[SwipeCard]:
        stmt = select(SWIPE_CARD_TABLE).where(SWIPE_CARD_TABLE.c.user_id.in_(user_ids))
        result = (await self._session.execute(stmt)).all()
        return [self._load(row) for row in result]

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


class DecoratedSqlSwipeCardGateway(SwipeCardGateway):
    def __init__(
        self, swipe_card_gateway: SwipeCardGateway, image_gateway: ImageGateway
    ) -> None:
        self._swipe_card_gateway = swipe_card_gateway
        self._image_gateway = image_gateway

    async def find_random(self, exclude_user_id: UserID) -> SwipeCard | None:
        card = await self._swipe_card_gateway.find_random(exclude_user_id)
        if card is None or card.logo_url is None:
            return card
        presigned_url = await self._image_gateway.get_presigned_url(card.logo_url)
        return SwipeCard(
            id=card.id,
            age=card.age,
            gender=card.gender,
            user_id=card.user_id,
            logo_url=presigned_url,
            fullname=card.fullname,
            interests=card.interests,
            city=card.city,
            created_at=card.created_at,
            updated_at=card.updated_at,
        )

    async def find_by_id(self, id: SwipeCardID) -> SwipeCard | None:
        card = await self._swipe_card_gateway.find_by_id(id)
        if card is None or card.logo_url is None:
            return card
        presigned_url = await self._image_gateway.get_presigned_url(card.logo_url)
        return SwipeCard(
            id=card.id,
            age=card.age,
            gender=card.gender,
            user_id=card.user_id,
            logo_url=presigned_url,
            fullname=card.fullname,
            interests=card.interests,
            city=card.city,
            created_at=card.created_at,
            updated_at=card.updated_at,
        )

    async def find_by_user_ids(self, user_ids: list[UserID]) -> list[SwipeCard]:
        cards = await self._swipe_card_gateway.find_by_user_ids(user_ids)
        return [
            card
            if card.logo_url is None
            else SwipeCard(
                id=card.id,
                age=card.age,
                gender=card.gender,
                user_id=card.user_id,
                logo_url=await self._image_gateway.get_presigned_url(card.logo_url),
                fullname=card.fullname,
                interests=card.interests,
                city=card.city,
                created_at=card.created_at,
                updated_at=card.updated_at,
            )
            for card in cards
        ]
