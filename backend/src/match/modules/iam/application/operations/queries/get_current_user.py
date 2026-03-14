from dataclasses import dataclass

from match import IdenityProvder, Request, RequestHandler
from match.modules.iam.application.common.application_error import ApplicationError, ErrorType
from match.modules.iam.application.models.user import User
from match.modules.iam.application.ports.user_gateway import UserGateway


@dataclass(slots=True, frozen=True)
class GetCurrentUser(Request[User]): ...


class GetCurrentUserHandler(RequestHandler[GetCurrentUser, User]):
    def __init__(self, user_gateway: UserGateway, identity_provider: IdenityProvder) -> None:
        self._user_gateway = user_gateway
        self._identity_provider = identity_provider

    async def handle(self, request: GetCurrentUser) -> User:
        current_user_id = self._identity_provider.get_current_user_id()
        user = await self._user_gateway.find_by_id(id=current_user_id)
        if user is None:
            message = f"User with id: '{current_user_id}' not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        return user
