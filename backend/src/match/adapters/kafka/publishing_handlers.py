from faststream.kafka import KafkaBroker

from match import NotificationHandler
from match.adapters.kafka.publishing_events import (
    KafkaSwipeCreated,
    KafkaTransactionCreated,
    KafkaUserInterestsChanged,
)
from match.modules.iam.application.common.application_error import ApplicationError, ErrorType
from match.modules.iam.domain.user_events import UserInterestsChanged
from match.modules.matching.application.ports.swipe_card_gateway import SwipeCardGateway
from match.modules.matching.domain.swipe_events import SwipeCreated
from match.modules.transactions.domain.transaction_events import TransactionCreated


class SwipeCreatedHandler(NotificationHandler[SwipeCreated]):
    def __init__(self, kafka_broker: KafkaBroker, card_gateway: SwipeCardGateway) -> None:
        self._kafka_broker = kafka_broker
        self._swipe_card_gateway = card_gateway

    async def handle(self, notification: SwipeCreated) -> None:
        swipe_card = await self._swipe_card_gateway.find_by_id(notification.card_id)
        if swipe_card is None:
            messsage = f"Swipe card with id {notification.card_id} not found"
            raise ApplicationError(message=messsage, error_type=ErrorType.NOT_FOUND)

        await self._kafka_broker.publish(
            KafkaSwipeCreated(
                id=notification.id,
                swiper_id=notification.swiper_id,
                swiped_user_id=swipe_card.user_id,
                direction=notification.direction,
            ),
            topic="swipe.created",
        )


class UserInterestsChangedHandler(NotificationHandler[UserInterestsChanged]):
    def __init__(self, kafka_broker: KafkaBroker) -> None:
        self._kafka_broker = kafka_broker

    async def handle(self, notification: UserInterestsChanged) -> None:
        await self._kafka_broker.publish(
            KafkaUserInterestsChanged(id=notification.id, interests=notification.interests),
            topic="interests.changed",
        )


class TransactionCreatedHandler(NotificationHandler[TransactionCreated]):
    def __init__(self, kafka_broker: KafkaBroker) -> None:
        self._kafka_broker = kafka_broker

    async def handle(self, notification: TransactionCreated) -> None:
        await self._kafka_broker.publish(
            KafkaTransactionCreated(
                id=notification.id,
                user_id=notification.user_id,
                party_rk=notification.party_rk,
                merchant=notification.merchant,
                category=notification.category,
                transaction_rk=notification.transaction_rk,
                merchant_type_code=notification.merchant_type_code,
                real_transaction_datetime=notification.real_transaction_datetime,
            ),
            topic="transaction.created",
        )
