from dataclasses import dataclass

from match import IdenityProvder, Request, RequestHandler, UserID
from match.modules.iam.application.common.application_error import ApplicationError, ErrorType
from match.modules.iam.application.models.user import User
from match.modules.iam.application.ports.user_gateway import UserGateway


@dataclass(slots=True, frozen=True)
class GetUseById(Request[User]):
    id: UserID


class GetUseByIdHandler(RequestHandler[GetUseById, User]):
    def __init__(self, user_gateway: UserGateway, identity_provider: IdenityProvder) -> None:
        self._user_gateway = user_gateway
        self._identity_provider = identity_provider

    async def handle(self, request: GetUseById) -> User:
        self._identity_provider.require_authentication()
        user = await self._user_gateway.find_by_id(id=request.id)
        if user is None:
            message = f"User with id: '{request.id}' not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        return user
