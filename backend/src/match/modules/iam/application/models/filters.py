from dataclasses import dataclass, field
from typing import Literal

from match import UserRole

SORT = Literal["asc", "desc"]


@dataclass(slots=True, frozen=True)
class UserFilters:
    role: UserRole | None = field(default=None)
    sort: SORT = field(default="asc")
