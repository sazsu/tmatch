from dataclasses import dataclass

from match import Commiter, IdenityProvder, Publisher, Request, RequestHandler, UserID
from match.modules.messaging.domain.chat_entity import ChatEntity
from match.modules.messaging.domain.chat_id import ChatID
from match.modules.messaging.domain.chat_repository import ChatRepository


@dataclass(slots=True, frozen=True)
class CreateChat(Request[ChatID]):
    member_id: UserID


class CreateChatHandler(RequestHandler[CreateChat, ChatID]):
    def __init__(
        self,
        commiter: Commiter,
        publisher: Publisher,
        identity_provider: IdenityProvder,
        chat_repository: ChatRepository,
    ) -> None:
        self._commiter = commiter
        self._publisher = publisher
        self._identity_provider = identity_provider
        self._chat_repository = chat_repository

    async def handle(self, request: CreateChat) -> ChatID:
        current_user_id = self._identity_provider.get_current_user_id()
        chat = ChatEntity.create_chat(owner=current_user_id, member=request.member_id)
        await self._chat_repository.add(chat=chat)

        for notification in chat.raise_notifications():
            await self._publisher.publish(notification)

        await self._commiter.commit()
        return chat.id
