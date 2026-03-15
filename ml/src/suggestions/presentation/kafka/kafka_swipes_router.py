from faststream import Logger
from faststream.kafka import KafkaRouter

from suggestions.presentation.kafka.kafka_events import SwipeCreated

SWIPES_ROUTER = KafkaRouter()


@SWIPES_ROUTER.subscriber("tmatch-dev")
async def process_swipe(msg: SwipeCreated, logger: Logger) -> None: ...
