from dataclasses import dataclass

from match import IdenityProvder, Request, RequestHandler
from match.modules.iam.application.models.filters import UserFilters
from match.modules.iam.application.models.pagination import Pagination
from match.modules.iam.application.models.user import User
from match.modules.iam.application.ports.user_gateway import UserGateway


@dataclass(slots=True, frozen=True)
class GetAllUsers(Request[list[User]]):
    filters: UserFilters
    pagination: Pagination


class GetAllUsersHandler(RequestHandler[GetAllUsers, list[User]]):
    def __init__(self, user_gateway: UserGateway, identity_provider: IdenityProvder) -> None:
        self._user_gateway = user_gateway
        self._identity_provider = identity_provider

    async def handle(self, request: GetAllUsers) -> list[User]:
        self._identity_provider.require_authentication()
        users = await self._user_gateway.find_all(
            pagination=request.pagination, filters=request.filters
        )
        return users
