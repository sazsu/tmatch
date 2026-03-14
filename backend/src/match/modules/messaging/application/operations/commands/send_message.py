from dataclasses import dataclass

from match import Commiter, IdenityProvder, Publisher, Request, RequestHandler
from match.modules.messaging.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.messaging.domain.chat_id import ChatID
from match.modules.messaging.domain.chat_repository import ChatRepository
from match.modules.messaging.domain.message_entity import MessageEntity
from match.modules.messaging.domain.message_id import MessageID
from match.modules.messaging.domain.message_repository import MessageRepository


@dataclass(slots=True, frozen=True)
class SendMessage(Request[MessageID]):
    chat_id: ChatID
    content: str


class SendMessageHandler(RequestHandler[SendMessage, MessageID]):
    def __init__(
        self,
        message_repository: MessageRepository,
        chat_repository: ChatRepository,
        commiter: Commiter,
        publisher: Publisher,
        identity_provider: IdenityProvder,
    ) -> None:
        self._message_repository = message_repository
        self._chat_repository = chat_repository
        self._commiter = commiter
        self._publisher = publisher
        self._identity_provider = identity_provider

    async def handle(self, request: SendMessage) -> MessageID:
        current_user_id = self._identity_provider.get_current_user_id()
        chat = await self._chat_repository.find_by_id(id=request.chat_id)
        if chat is None:
            message = f"Not found: chat with id: '{request.chat_id}' not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        if current_user_id not in (chat.chat_owner, chat.chat_member):
            message = f"Forbidden: user with id: '{current_user_id}' is not member of chat"
            raise ApplicationError(message=message, error_type=ErrorType.UNAUTHORIZED)

        message_entity = MessageEntity.create_message(
            chat_id=request.chat_id, owner=current_user_id, content=request.content
        )
        await self._message_repository.add(message=message_entity)

        for notification in message_entity.raise_notifications():
            await self._publisher.publish(notification)

        await self._commiter.commit()
        return message_entity.id
