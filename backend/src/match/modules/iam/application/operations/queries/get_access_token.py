from dataclasses import dataclass

from match import Request, RequestHandler
from match.modules.iam.application.common.application_error import ApplicationError, ErrorType
from match.modules.iam.application.ports.token_context import TokenContext
from match.modules.iam.application.ports.user_gateway import UserGateway


@dataclass(slots=True, frozen=True)
class GetAccessToken(Request[str]):
    refresh_token: str


class GetAccessTokenHandler(RequestHandler[GetAccessToken, str]):
    def __init__(self, token_context: TokenContext, user_gateway: UserGateway) -> None:
        self._token_context = token_context
        self._user_gateway = user_gateway

    async def handle(self, request: GetAccessToken) -> str:
        user_id = self._token_context.decode_refresh_token(token=request.refresh_token)
        user = await self._user_gateway.find_by_id(id=user_id)
        if user is None:
            message = f"User with id: '{user_id}' not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        return self._token_context.create_access_token(id=user.id, role=user.role)
