from faststream.kafka import KafkaBroker

from match import Notification, NotificationHandler
from match.adapters.kafka.topics_registry import NotificationTopicsRegistry


class KafkaPublishingHandler(NotificationHandler[Notification]):
    def __init__(
        self, broker: KafkaBroker, topics_registry: NotificationTopicsRegistry
    ) -> None:
        self._broker = broker
        self._topics_registry = topics_registry

    async def handle(self, notification: Notification) -> None:
        topics = self._topics_registry.get_notification_topics(type(notification))
        for topic in topics:
            print(f"Publishing {notification} to {topic}")
            await self._broker.publish(notification, topic=topic)
