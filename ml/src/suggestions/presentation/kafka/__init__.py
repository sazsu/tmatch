from faststream.kafka import KafkaBroker

from suggestions.presentation.kafka.kafka_interests_router import INTERESTS_ROUTER
from suggestions.presentation.kafka.kafka_swipes_router import SWIPES_ROUTER
from suggestions.presentation.kafka.kafka_transactions_router import TRANSACTIONS_ROUTER


def setup_kafka_routers(broker: KafkaBroker) -> None:
    broker.include_router(SWIPES_ROUTER)
    broker.include_router(TRANSACTIONS_ROUTER)
    broker.include_router(INTERESTS_ROUTER)
