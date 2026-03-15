from dataclasses import dataclass

from match import UserID


@dataclass(slots=True, frozen=True)
class User:
    id: UserID
