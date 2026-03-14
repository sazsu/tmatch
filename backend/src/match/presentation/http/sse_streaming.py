import asyncio
from collections import defaultdict

from match import NotificationHandler
from match.modules.messaging.domain.chat_id import ChatID
from match.modules.messaging.domain.message_events import MessageCreated


class SSEBroker:
    def __init__(self) -> None:
        self._queues: dict[ChatID, set[asyncio.Queue]] = defaultdict(set)

    def subscribe(self, chat_id: ChatID) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue()
        self._queues[chat_id].add(queue)
        return queue

    def unsubscribe(self, chat_id: ChatID, q: asyncio.Queue) -> None:
        self._queues[chat_id].discard(q)

    async def publish(self, chat_id: ChatID, data: dict) -> None:
        for queue in list(self._queues.get(chat_id, [])):
            await queue.put(data)


class MessageCreatedSSEHandler(NotificationHandler[MessageCreated]):
    def __init__(self, broker: SSEBroker) -> None:
        self._broker = broker

    async def handle(self, notification: MessageCreated) -> None:
        await self._broker.publish(
            chat_id=notification.chat_id,
            data={
                "id": str(notification.id),
                "chat_id": str(notification.chat_id),
                "owner_id": str(notification.owner_id),
                "content": notification.content,
            },
        )
