from dataclasses import dataclass

from match import UserID


@dataclass(frozen=True, slots=True)
class SwipeCard:
    user_id: UserID
    # TODO: add more fields
