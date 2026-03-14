from abc import ABC, abstractmethod

from match.modules.moderation.domain.complaint_entity import ComplaintEntity


class ComplaintRepository(ABC):
    @abstractmethod
    async def add(self, complaint: ComplaintEntity) -> None: ...
