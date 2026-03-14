from dataclasses import dataclass, field


@dataclass(slots=True, frozen=True)
class Pagination:
    limit: int = field(default=100)
    offset: int = field(default=0)
