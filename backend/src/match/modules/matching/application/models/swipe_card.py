from dataclasses import dataclass
from datetime import datetime

from match import UserID


@dataclass(frozen=True, slots=True)
class SwipeCard:
    user_id: UserID
    logo_url: str | None
    fullname: str | None
    interests: list[str]
    created_at: datetime
    updated_at: datetime
