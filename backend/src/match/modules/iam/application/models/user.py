from dataclasses import dataclass
from datetime import datetime

from match import UserID


@dataclass(slots=True, frozen=True)
class User:
    id: UserID
    logo_url: str | None
    email: str | None
    fullname: str | None
    interests: list[str]
    created_at: datetime
    updated_at: datetime
