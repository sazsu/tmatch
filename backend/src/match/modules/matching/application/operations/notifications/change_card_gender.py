from dataclasses import dataclass

from match import Commiter, Notification, NotificationHandler, Publisher, UserGender, UserID
from match.modules.matching.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.matching.domain.swipe_card_repository import SwipeCardRepository


@dataclass(slots=True, frozen=True)
class UserGenderChanged(Notification):
    id: UserID
    gender: UserGender | None


class ChangeCardGender(NotificationHandler[UserGenderChanged]):
    def __init__(
        self,
        commiter: Commiter,
        publisher: Publisher,
        swipe_card_repository: SwipeCardRepository,
    ) -> None:
        self._commiter = commiter
        self._publisher = publisher
        self._swipe_card_repository = swipe_card_repository

    async def handle(self, notification: UserGenderChanged) -> None:
        swipe_card = await self._swipe_card_repository.find_by_user_id(notification.id)
        if swipe_card is None:
            message = f"Swipe card for user with id: {notification.id} not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        swipe_card.change_gender(notification.gender)

        for card_notification in swipe_card.raise_notifications():
            await self._publisher.publish(card_notification)

        await self._commiter.flush()
