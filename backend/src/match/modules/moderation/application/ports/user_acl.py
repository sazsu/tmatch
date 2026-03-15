from abc import ABC, abstractmethod
from dataclasses import dataclass

from match import UserID


@dataclass(slots=True, frozen=True)
class User:
    id: UserID


class UserACL(ABC):
    @abstractmethod
    async def find_by_id(self, id: UserID) -> User | None: ...
