from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class MakeSwipeResponse:
    matched: bool
