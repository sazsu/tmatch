from dataclasses import dataclass
from uuid import UUID

from match import Commiter, Notification, NotificationHandler, Publisher
from match.modules.messaging.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.messaging.application.ports.swipe_card_acl import SwipeCardACL
from match.modules.messaging.domain.chat_entity import ChatEntity
from match.modules.messaging.domain.chat_repository import ChatRepository


@dataclass(slots=True, frozen=True)
class MatchCreated(Notification):
    id: UUID
    card_id: UUID
    matched_card_id: UUID


class CreateChatOnMatch(NotificationHandler[MatchCreated]):
    def __init__(
        self,
        commiter: Commiter,
        publisher: Publisher,
        swipe_card_acl: SwipeCardACL,
        chat_repository: ChatRepository,
    ) -> None:
        self._commiter = commiter
        self._publisher = publisher
        self._swipe_card_acl = swipe_card_acl
        self._chat_repository = chat_repository

    async def handle(self, notification: MatchCreated) -> None:
        card = await self._swipe_card_acl.find_by_id(notification.card_id)
        if card is None:
            message = f"Not found: Card with id {notification.card_id} not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        matched_card = await self._swipe_card_acl.find_by_id(notification.matched_card_id)
        if matched_card is None:
            message = f"Not found: Card with id {notification.matched_card_id} not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        chat = ChatEntity.create_chat(owner=card.user_id, member=matched_card.user_id)
        await self._chat_repository.add(chat=chat)

        for chat_notification in chat.raise_notifications():
            await self._publisher.publish(chat_notification)
