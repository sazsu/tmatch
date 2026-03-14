from dataclasses import dataclass

from match import Commiter, Publisher, Request, RequestHandler
from match.modules.iam.application.ports.token_context import TokenContext
from match.modules.iam.domain.user_entity import UserEntity
from match.modules.iam.domain.user_repository import UserRepository


@dataclass(slots=True, frozen=True)
class LoginUser(Request[tuple[str, str]]):
    oauth_account_id: str
    email: str | None


class LoginUserHandler(RequestHandler[LoginUser, tuple[str, str]]):
    def __init__(
        self,
        commiter: Commiter,
        publisher: Publisher,
        user_repository: UserRepository,
        token_context: TokenContext,
    ) -> None:
        self._publisher = publisher
        self._commiter = commiter
        self._token_context = token_context
        self._user_repository = user_repository

    async def handle(self, request: LoginUser) -> tuple[str, str]:
        user = await self._user_repository.find_by_account_id(request.oauth_account_id)
        if user is not None:
            access_token = self._token_context.create_access_token(id=user.id)
            refresh_token = self._token_context.create_refresh_token(id=user.id)
            return access_token, refresh_token

        user = UserEntity.create_user(
            oauth_account_id=request.oauth_account_id, email=request.email
        )
        await self._user_repository.add(user=user)
        for notification in user.raise_notifications():
            await self._publisher.publish(notification=notification)

        access_token = self._token_context.create_access_token(id=user.id)
        refresh_token = self._token_context.create_refresh_token(id=user.id)
        await self._commiter.commit()
        return access_token, refresh_token
