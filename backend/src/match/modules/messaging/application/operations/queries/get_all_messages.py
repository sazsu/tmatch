from dataclasses import dataclass

from match import IdenityProvder, Request, RequestHandler
from match.modules.messaging.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.messaging.application.models.message import Message
from match.modules.messaging.application.models.pagination import Pagination
from match.modules.messaging.application.ports.message_gateway import MessageGateway
from match.modules.messaging.domain.chat_id import ChatID
from match.modules.messaging.domain.chat_repository import ChatRepository


@dataclass(slots=True, frozen=True)
class GetAllMessages(Request[list[Message]]):
    chat_id: ChatID
    pagination: Pagination


class GetAllMessagesHandler(RequestHandler[GetAllMessages, list[Message]]):
    def __init__(
        self,
        message_gateway: MessageGateway,
        chat_repository: ChatRepository,
        identity_provider: IdenityProvder,
    ) -> None:
        self._message_gateway = message_gateway
        self._chat_repository = chat_repository
        self._identity_provider = identity_provider

    async def handle(self, request: GetAllMessages) -> list[Message]:
        current_user_id = self._identity_provider.get_current_user_id()
        chat = await self._chat_repository.find_by_id(id=request.chat_id)
        if chat is None:
            message = f"Not found: chat with id: '{request.chat_id}' not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        if current_user_id not in (chat.chat_owner, chat.chat_member):
            message = f"Forbidden: user with id: '{current_user_id}' is not member of chat"
            raise ApplicationError(message=message, error_type=ErrorType.UNAUTHORIZED)

        return await self._message_gateway.find_all(
            chat_id=request.chat_id, pagination=request.pagination
        )
