from typing import Protocol

from suggestions.shared.event_bus.markers import Notification


class Publisher(Protocol):
    async def publish(self, notification: Notification) -> None: ...
