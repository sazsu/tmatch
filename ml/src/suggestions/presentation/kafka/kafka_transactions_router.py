from dishka.integrations.faststream import FromDishka, inject
from faststream.kafka import KafkaRouter

from suggestions.application.operations.notifications.record_transaction import (
    RecordTransaction,
    RecordTransactionHandler,
)
from suggestions.presentation.kafka.kafka_events import TransactionCreated

TRANSACTIONS_ROUTER = KafkaRouter()


@TRANSACTIONS_ROUTER.subscriber("transaction.created")
@inject
async def process_transaction(
    msg: TransactionCreated,
    handler: FromDishka[RecordTransactionHandler],
) -> None:
    await handler.handle(
        RecordTransaction(
            user_id=msg.user_id,
            category=msg.category,
            merchant=msg.merchant,
        )
    )
