from sqlalchemy.ext.asyncio import AsyncSession

from match.modules.moderation.domain.complaint_entity import ComplaintEntity
from match.modules.moderation.domain.complaint_repository import ComplaintRepository


class SqlComplaintRepository(ComplaintRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, complaint: ComplaintEntity) -> None:
        self._session.add(complaint)
        await self._session.flush()
