from match import NotificationHandler
from match.modules.iam.domain.user_events import UserCreated
from match.modules.matching.domain.swipe_card_entity import SwipeCardEntity
from match.modules.matching.domain.swipe_card_repository import SwipeCardRepository


class UserCreatedHandler(NotificationHandler[UserCreated]):
    def __init__(self, swipe_card_repository: SwipeCardRepository) -> None:
        self._swipe_card_repository = swipe_card_repository

    async def handle(self, notification: UserCreated) -> None:
        swipe_card = SwipeCardEntity.create(notification.id)
        await self._swipe_card_repository.add(swipe_card)
