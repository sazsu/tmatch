from dataclasses import dataclass
from datetime import datetime

from match import UserGender, UserID


@dataclass(slots=True, frozen=True)
class User:
    id: UserID
    logo_url: str | None
    age: int | None
    gender: UserGender | None
    email: str | None
    fullname: str | None
    interests: list[str]
    city: str | None
    created_at: datetime
    updated_at: datetime
