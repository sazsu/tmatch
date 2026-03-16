from dataclasses import dataclass

from suggestions.application.common.interaction_type import InteractionType
from suggestions.application.ports.affinity_gateway import AffinityGateway
from suggestions.application.ports.similarity_gateway import SimilarityGateway
from suggestions.shared.user_id import UserID


@dataclass(frozen=True, slots=True)
class RecordSwipe:
    swiper_id: UserID
    candidate_id: UserID
    action: InteractionType


class RecordSwipeHandler:
    def __init__(
        self,
        similarity_gateway: SimilarityGateway,
        affinity_gateway: AffinityGateway,
    ) -> None:
        self._similarity_gateway = similarity_gateway
        self._affinity_gateway = affinity_gateway

    async def handle(self, request: RecordSwipe) -> None:
        await self._affinity_gateway.mark_interacted(
            user_id=request.swiper_id,
            candidate_id=request.candidate_id,
        )

        candidate_vector = await self._similarity_gateway.get_vector(request.candidate_id)
        if candidate_vector is None:
            return

        await self._affinity_gateway.record_interaction(
            user_id=request.swiper_id,
            candidate_id=request.candidate_id,
            candidate_vector=candidate_vector,
            action=request.action,
        )
