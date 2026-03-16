from dishka.integrations.faststream import FromDishka, inject
from faststream.kafka import KafkaRouter

from suggestions.application.common.interaction_type import InteractionType
from suggestions.application.operations.notifications.record_swipe import (
    RecordSwipe,
    RecordSwipeHandler,
)
from suggestions.presentation.kafka.kafka_events import SwipeCreated, SwipeDirection
from suggestions.shared.user_id import UserID

SWIPES_ROUTER = KafkaRouter()


@SWIPES_ROUTER.subscriber("swipe.created")
@inject
async def process_swipe(msg: SwipeCreated, handler: FromDishka[RecordSwipeHandler]) -> None:
    action = (
        InteractionType.LIKE
        if msg.direction == SwipeDirection.LIKE
        else InteractionType.DISLIKE
    )
    await handler.handle(
        RecordSwipe(swiper_id=msg.swiper_id, candidate_id=UserID(msg.card_id), action=action)
    )
