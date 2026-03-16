from dataclasses import dataclass, field

from suggestions.application.models.suggestion import Suggestion
from suggestions.application.ports.affinity_gateway import AffinityGateway
from suggestions.application.ports.similarity_gateway import SimilarityGateway
from suggestions.shared.user_id import UserID

_LIMIT: int = 20


@dataclass(frozen=True, slots=True)
class GetRecommendations:
    user_id: UserID
    limit: int = field(default=_LIMIT)


class GetRecommendationsHandler:
    def __init__(
        self,
        similarity_gateway: SimilarityGateway,
        affinity_gateway: AffinityGateway,
    ) -> None:
        self._similarity_gateway = similarity_gateway
        self._affinity_gateway = affinity_gateway

    async def handle(self, request: GetRecommendations) -> list[Suggestion]:
        query_vector = await self._affinity_gateway.get_preference_vector(request.user_id)
        if query_vector is None:
            query_vector = await self._similarity_gateway.get_vector(request.user_id)
        if query_vector is None:
            return []

        interacted_ids = await self._affinity_gateway.get_interacted_ids(request.user_id)

        candidates = await self._similarity_gateway.find_similar(
            query_vector=query_vector,
            limit=request.limit,
            exclude_ids=interacted_ids | {request.user_id},
        )
        return [Suggestion(user_id=uid, score=score) for uid, score in candidates]
