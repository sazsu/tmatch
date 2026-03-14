from abc import ABC
from collections.abc import Hashable
from dataclasses import dataclass, field
from typing import Generic, TypeVar

from match.shared.event_bus.markers import Notification

TEntityID = TypeVar("TEntityID", bound=Hashable)


@dataclass(kw_only=True)
class DomainEntity(ABC, Generic[TEntityID]):
    id: TEntityID
    notifications: list[Notification] = field(default_factory=list)

    def add_notification(self, event: Notification) -> None:
        self.notifications.append(event)

    def raise_notifications(self) -> list[Notification]:
        events = self.notifications.copy()
        self.notifications.clear()
        return events

    def __hash__(self) -> int:
        return hash(self.id)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, DomainEntity):
            return NotImplemented
        return bool(self.id == other.id)
