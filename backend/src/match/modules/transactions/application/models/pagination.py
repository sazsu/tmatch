from dataclasses import dataclass, field


@dataclass(slots=True, frozen=True)
class Pagination:
    limit: int = field(default=25)
    offset: int = field(default=0)
