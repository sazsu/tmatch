from dataclasses import dataclass

from suggestions.application.ports.similarity_gateway import SimilarityGateway
from suggestions.shared.user_id import UserID


@dataclass(frozen=True, slots=True)
class RecordTransaction:
    user_id: UserID
    category: str
    merchant: str


class RecordTransactionHandler:
    def __init__(self, similarity_gateway: SimilarityGateway) -> None:
        self._similarity_gateway = similarity_gateway

    async def handle(self, request: RecordTransaction) -> None:
        interests = [request.category, request.merchant]
        await self._similarity_gateway.upsert(user_id=request.user_id, interests=interests)
