from dataclasses import dataclass

from match import IdenityProvder, Request, RequestHandler
from match.modules.iam.application.common.application_error import ApplicationError, ErrorType
from match.modules.iam.application.ports.password_hasher import PasswordHasher
from match.modules.iam.application.ports.token_context import TokenContext
from match.modules.iam.domain.user_repository import UserRepository


@dataclass(slots=True, frozen=True)
class LoginUser(Request[tuple[str, str]]):
    username: str
    password: str


class LoginUserHandler(RequestHandler[LoginUser, tuple[str, str]]):
    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        token_context: TokenContext,
        identity_provider: IdenityProvder,
    ) -> None:
        self._user_repository = user_repository
        self._password_hasher = password_hasher
        self._token_context = token_context
        self._identity_provider = identity_provider

    async def handle(self, request: LoginUser) -> tuple[str, str]:
        user = await self._user_repository.find_by_username(username=request.username)
        if user is None:
            message = f"Unauthenticated: User with username '{request.username}' not found"
            raise ApplicationError(message=message, error_type=ErrorType.UNAUTHENTICATED)

        is_password_correct = self._password_hasher.check_password(
            raw=request.password, hashed=user.password_hash
        )
        if not is_password_correct:
            message = (
                f"Unauthenticated: Invalid pwd for user with username '{request.username}'"
            )
            raise ApplicationError(message=message, error_type=ErrorType.UNAUTHENTICATED)

        refresh_token = self._token_context.create_refresh_token(id=user.id)
        access_token = self._token_context.create_access_token(id=user.id, role=user.role)
        return access_token, refresh_token
