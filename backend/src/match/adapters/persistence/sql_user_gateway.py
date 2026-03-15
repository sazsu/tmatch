from typing import Any

from sqlalchemy import Row
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql.operators import eq

from match import UserID
from match.adapters.persistence.sql_tables import USERS_TABLE
from match.modules.iam.application.models.user import User
from match.modules.iam.application.ports.image_gateway import ImageGateway
from match.modules.iam.application.ports.user_gateway import UserGateway
from match.modules.moderation.application.models.user import User as ModerationUser
from match.modules.moderation.application.ports.user_gateway import (
    UserGateway as ModerationUserGateway,
)


class SqlUserGateway(UserGateway):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_by_id(self, id: UserID) -> User | None:
        stmt = select(USERS_TABLE).where(eq(USERS_TABLE.c.id, id))
        result = (await self._session.execute(stmt)).first()
        return self._load(result) if result else None

    def _load(self, row: Row[Any]) -> User:
        return User(
            id=row.id,
            age=row.age,
            gender=row.gender,
            email=row.email,
            logo_url=row.logo_url,
            fullname=row.fullname,
            interests=row.interests,
            city=row.city,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )


class DecoratedSqlUserGateway(UserGateway):
    def __init__(self, user_gateway: UserGateway, image_gateway: ImageGateway) -> None:
        self._user_gateway = user_gateway
        self._image_gateway = image_gateway

    async def find_by_id(self, id: UserID) -> User | None:
        user = await self._user_gateway.find_by_id(id=id)
        if user is None:
            return None

        if user.logo_url is not None:
            logo_url = await self._image_gateway.get_presigned_url(user.logo_url)
            return User(
                id=user.id,
                age=user.age,
                gender=user.gender,
                email=user.email,
                logo_url=logo_url,
                fullname=user.fullname,
                interests=user.interests,
                city=user.city,
                created_at=user.created_at,
                updated_at=user.updated_at,
            )

        return user


class SqlModerationUserGateway(ModerationUserGateway):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_by_id(self, id: UserID) -> ModerationUser | None:
        stmt = select(USERS_TABLE).where(eq(USERS_TABLE.c.id, id))
        result = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._load(result) if result else None

    def _load(self, row: Row[Any]) -> ModerationUser:
        return ModerationUser(id=row.id)
