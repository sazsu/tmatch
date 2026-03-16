from dataclasses import dataclass

from suggestions.shared.user_id import UserID


@dataclass(frozen=True, slots=True)
class Suggestion:
    user_id: UserID
    score: float
