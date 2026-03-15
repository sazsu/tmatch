from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID

from match import UserID


@dataclass(slots=True, frozen=True)
class SwipeCard:
    id: UUID
    user_id: UserID


class SwipeCardACL(ABC):
    @abstractmethod
    async def find_by_id(self, card_id: UUID) -> SwipeCard | None: ...
