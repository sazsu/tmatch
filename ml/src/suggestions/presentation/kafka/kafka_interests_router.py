from dishka.integrations.faststream import FromDishka, inject
from faststream.kafka import KafkaRouter

from suggestions.application.operations.notifications.upsert_user_profile import (
    UpsertUserProfile,
    UpsertUserProfileHandler,
)
from suggestions.presentation.kafka.kafka_events import UserInterestsChanged

INTERESTS_ROUTER = KafkaRouter()


@INTERESTS_ROUTER.subscriber("interests.changed")
@inject
async def process_interests(
    msg: UserInterestsChanged, handler: FromDishka[UpsertUserProfileHandler]
) -> None:
    await handler.handle(UpsertUserProfile(user_id=msg.id, interests=msg.interests))
