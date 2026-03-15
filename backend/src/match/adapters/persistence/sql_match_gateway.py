from typing import Any

from sqlalchemy import Row, func, select, union_all
from sqlalchemy.ext.asyncio import AsyncSession

from match import UserID
from match.adapters.persistence.sql_tables import MATCHES_TABLE, SWIPE_CARD_TABLE
from match.modules.iam.application.ports.image_gateway import ImageGateway
from match.modules.matching.application.models.pagination import Pagination
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.application.ports.match_gateway import MatchGateway


class SqlMatchGateway(MatchGateway):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_all(
        self, user_id: UserID, pagination: Pagination
    ) -> tuple[list[SwipeCard], int]:
        my_card_id = (
            select(SWIPE_CARD_TABLE.c.id)
            .where(SWIPE_CARD_TABLE.c.user_id == user_id)
            .scalar_subquery()
        )
        as_initiator = (
            select(SWIPE_CARD_TABLE)
            .join(MATCHES_TABLE, MATCHES_TABLE.c.matched_card_id == SWIPE_CARD_TABLE.c.id)
            .where(MATCHES_TABLE.c.card_id == my_card_id)
        )
        as_recipient = (
            select(SWIPE_CARD_TABLE)
            .join(MATCHES_TABLE, MATCHES_TABLE.c.card_id == SWIPE_CARD_TABLE.c.id)
            .where(MATCHES_TABLE.c.matched_card_id == my_card_id)
        )
        combined = union_all(as_initiator, as_recipient).subquery()

        total_stmt = select(func.count()).select_from(combined)
        total = (await self._session.execute(total_stmt)).scalar_one()

        stmt = select(combined).limit(pagination.limit).offset(pagination.offset)
        rows = (await self._session.execute(stmt)).all()
        return [self._load(row) for row in rows], total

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


class DecoratedSqlMatchGateway(MatchGateway):
    def __init__(self, match_gateway: MatchGateway, image_gateway: ImageGateway) -> None:
        self._match_gateway = match_gateway
        self._image_gateway = image_gateway

    async def find_all(
        self, user_id: UserID, pagination: Pagination
    ) -> tuple[list[SwipeCard], int]:
        cards, total = await self._match_gateway.find_all(user_id, pagination)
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
