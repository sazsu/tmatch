from dataclasses import dataclass

from match import Commiter, IdenityProvder, Publisher, Request, RequestHandler, UserID, UserRole
from match.modules.iam.application.common.application_error import ApplicationError, ErrorType
from match.modules.iam.application.ports.password_hasher import PasswordHasher
from match.modules.iam.domain.user_repository import UserRepository


@dataclass(slots=True, frozen=True)
class UpdateUser(Request[None]):
    id: UserID
    role: UserRole
    password: str


class UpdateUserHandler(RequestHandler[UpdateUser, None]):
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

    async def handle(self, request: UpdateUser) -> None:
        current_user_role = self._identity_provider.get_current_user_role()
        current_user_id = self._identity_provider.get_current_user_id()
        if current_user_role != UserRole.ADMIN and request.id != current_user_id:
            message = "Forbidden: Insufficient permissions"
            raise ApplicationError(message=message, error_type=ErrorType.UNAUTHORIZED)

        user = await self._user_repository.find_by_id(id=request.id)
        if user is None:
            message = f"User with id: '{request.id}' not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        if current_user_role != UserRole.ADMIN and user.role != request.role:
            message = "Forbidden: Insufficient permissions"
            raise ApplicationError(message=message, error_type=ErrorType.UNAUTHORIZED)

        password = self._password_hasher.hash_password(raw_password=request.password)
        user.change_password(new_password=password)
        user.change_role(new_role=request.role)

        for user_notification in user.raise_notifications():
            await self._publisher.publish(notification=user_notification)

        await self._commiter.commit()
