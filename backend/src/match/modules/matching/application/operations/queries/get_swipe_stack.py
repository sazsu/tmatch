from dataclasses import dataclass, field

from match import IdenityProvder, Request, RequestHandler
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.application.ports.recommendation_service import (
    RecommendationService,
)
from match.modules.matching.application.ports.swipe_card_gateway import SwipeCardGateway


@dataclass(frozen=True, slots=True)
class GetSwipeStack(Request[list[SwipeCard]]):
    limit: int = field(default=10)


class GetSwipeStackHandler(RequestHandler[GetSwipeStack, list[SwipeCard]]):
    def __init__(
        self,
        recommendation_service: RecommendationService,
        swipe_card_gateway: SwipeCardGateway,
        identity_provider: IdenityProvder,
    ) -> None:
        self._recommendations = recommendation_service
        self._swipe_card_gateway = swipe_card_gateway
        self._identity_provider = identity_provider

    async def handle(self, request: GetSwipeStack) -> list[SwipeCard]:
        current_user_id = self._identity_provider.get_current_user_id()

        recommended_ids = await self._recommendations.get_recommended_user_ids(
            for_user_id=current_user_id,
            limit=request.limit,
        )

        if not recommended_ids:
            return []

        cards = await self._swipe_card_gateway.get_by_user_ids(user_ids=recommended_ids)
        return cards
