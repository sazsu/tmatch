from faststream import Logger
from faststream.kafka import KafkaRouter

from suggestions.presentation.kafka.kafka_events import TransactionCreated

TRANSACTIONS_ROUTER = KafkaRouter()


@TRANSACTIONS_ROUTER.subscriber("transaction.created")
async def process_transaction(msg: TransactionCreated, logger: Logger) -> None: ...
