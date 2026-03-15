from abc import ABC, abstractmethod

from match.modules.matching.domain.match_entity import MatchEntity
from match.modules.matching.domain.match_id import MatchID


class MatchRepository(ABC):
    @abstractmethod
    async def add(self, match: MatchEntity) -> None: ...
    @abstractmethod
    async def find_by_id(self, match_id: MatchID) -> MatchEntity | None: ...
