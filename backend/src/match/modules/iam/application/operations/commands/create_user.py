from dataclasses import dataclass

from match import Commiter, IdenityProvder, Publisher, Request, RequestHandler, UserID, UserRole
from match.modules.iam.application.common.application_error import ApplicationError, ErrorType
from match.modules.iam.application.ports.password_hasher import PasswordHasher
from match.modules.iam.domain.user_entity import UserEntity
from match.modules.iam.domain.user_repository import UserRepository


@dataclass(slots=True, frozen=True)
class CreateUser(Request[UserID]):
    role: UserRole
    username: str
    password: str


class CreateUserHandler(RequestHandler[CreateUser, UserID]):
    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        identity_provider: IdenityProvder,
        commiter: Commiter,
        publisher: Publisher,
    ) -> None:
        self._user_repository = user_repository
        self._password_hasher = password_hasher
        self._identity_provider = identity_provider
        self._commiter = commiter
        self._publisher = publisher

    async def handle(self, request: CreateUser) -> UserID:
        current_user_role = self._identity_provider.get_current_user_role()
        if current_user_role != UserRole.ADMIN:
            message = "Forbidden: Insufficient permissions"
            raise ApplicationError(message=message, error_type=ErrorType.UNAUTHENTICATED)

        password = self._password_hasher.hash_password(raw_password=request.password)
        user = UserEntity.create(
            role=request.role, username=request.username, password_hash=password
        )
        await self._user_repository.add(user=user)

        for user_notification in user.raise_notifications():
            await self._publisher.publish(notification=user_notification)

        await self._commiter.commit()
        return user.id
