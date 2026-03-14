from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql.operators import eq

from match import UserID
from match.modules.iam.application.common.application_error import ApplicationError, ErrorType
from match.modules.iam.domain.user_entity import UserEntity
from match.modules.iam.domain.user_repository import UserRepository


class SqlUserRepository(UserRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, user: UserEntity) -> None:
        self._session.add(user)
        try:
            await self._session.flush()
        except IntegrityError as e:
            message = f"User with oauth_account_id: '{user.oauth_account_id}' already exists"
            raise ApplicationError(message=message, error_type=ErrorType.ALREADY_EXISTS) from e

    async def find_by_id(self, id: UserID) -> UserEntity | None:
        stmt = select(UserEntity).where(eq(UserEntity.id, id))  # type: ignore
        result = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._load(result) if result else None

    async def find_by_account_id(self, account_id: str) -> UserEntity | None:
        stmt = select(UserEntity).where(eq(UserEntity.oauth_account_id, account_id))  # type: ignore
        result = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._load(result) if result else None

    def _load(self, user_entity: UserEntity) -> UserEntity:
        object.__setattr__(user_entity, "notifications", [])
        return user_entity
