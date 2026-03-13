from dataclasses import dataclass

from match import UserRole


@dataclass(slots=True, frozen=True)
class UpdateUserHttpRequest:
    role: UserRole
    password: str
