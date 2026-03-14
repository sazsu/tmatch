from dataclasses import dataclass

from match import IdenityProvder, Request, RequestHandler
from match.modules.messaging.application.models.chat import Chat
from match.modules.messaging.application.models.pagination import Pagination
from match.modules.messaging.application.ports.chat_gateway import ChatGateway


@dataclass(slots=True, frozen=True)
class GetAllChats(Request[list[Chat]]):
    pagination: Pagination


class GetAllChatsHandler(RequestHandler[GetAllChats, list[Chat]]):
    def __init__(self, chat_gateway: ChatGateway, identity_provider: IdenityProvder) -> None:
        self._chat_gateway = chat_gateway
        self._identity_provider = identity_provider

    async def handle(self, request: GetAllChats) -> list[Chat]:
        current_user_id = self._identity_provider.get_current_user_id()
        chats = await self._chat_gateway.find_all(
            user_id=current_user_id, pagination=request.pagination
        )
        return chats
