from dataclasses import dataclass

from match import IdenityProvder, Request, RequestHandler
from match.modules.matching.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.application.ports.recomendation_gateway import RecomendationGateway
from match.modules.matching.application.ports.swipe_card_gateway import SwipeCardGateway


@dataclass(frozen=True, slots=True)
class GetSwipeCards(Request[list[SwipeCard]]):
    limit: int = 10


class GetSwipeCardsHandler(RequestHandler[GetSwipeCards, list[SwipeCard]]):
    def __init__(
        self,
        swipe_card_gateway: SwipeCardGateway,
        identity_provider: IdenityProvder,
        recomendation_gateway: RecomendationGateway,
    ) -> None:
        self._swipe_card_gateway = swipe_card_gateway
        self._identity_provider = identity_provider
        self._recomendation_gateway = recomendation_gateway

    async def handle(self, request: GetSwipeCards) -> list[SwipeCard]:
        current_user_id = self._identity_provider.get_current_user_id()
        recomended_ids = await self._recomendation_gateway.find_recomendations(
            user_id=current_user_id, limit=request.limit
        )
        swipe_cards = await self._swipe_card_gateway.find_by_user_ids(user_ids=recomended_ids)
        if not swipe_cards:
            message = "Not found: No more cards to show"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        return swipe_cards
