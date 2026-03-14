from dataclasses import dataclass

from match import Commiter, Notification, NotificationHandler, Publisher, UserID
from match.modules.matching.domain.swipe_card_entity import SwipeCardEntity
from match.modules.matching.domain.swipe_card_repository import SwipeCardRepository


@dataclass(slots=True, frozen=True)
class UserCreated(Notification):
    id: UserID
    age: int | None
    fullname: str | None
    logo_url: str | None
    interests: list[str]


class UserCreatedHandler(NotificationHandler[UserCreated]):
    def __init__(
        self,
        commiter: Commiter,
        publisher: Publisher,
        swipe_card_repository: SwipeCardRepository,
    ) -> None:
        self._commiter = commiter
        self._publisher = publisher
        self._swipe_card_repository = swipe_card_repository

    async def handle(self, notification: UserCreated) -> None:
        swipe_card = SwipeCardEntity.create(
            user_id=notification.id,
            age=notification.age,
            fullname=notification.fullname,
            logo_url=notification.logo_url,
            interests=notification.interests,
        )
        await self._swipe_card_repository.add(swipe_card)

        for card_notification in swipe_card.raise_notifications():
            await self._publisher.publish(card_notification)

        await self._commiter.commit()
