from dataclasses import dataclass
from datetime import datetime

from match import UserID, UserRole


@dataclass(slots=True, frozen=True)
class User:
    id: UserID
    username: str
    role: UserRole
    created_at: datetime
    updated_at: datetime
