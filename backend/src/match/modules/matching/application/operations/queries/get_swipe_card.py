from dataclasses import dataclass

from match import IdenityProvder, Request, RequestHandler
from match.modules.matching.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.application.ports.swipe_card_gateway import SwipeCardGateway


@dataclass(frozen=True, slots=True)
class GetSwipeCard(Request[SwipeCard]): ...


class GetSwipeCardHandler(RequestHandler[GetSwipeCard, SwipeCard]):
    def __init__(
        self,
        swipe_card_gateway: SwipeCardGateway,
        identity_provider: IdenityProvder,
    ) -> None:
        self._swipe_card_gateway = swipe_card_gateway
        self._identity_provider = identity_provider

    async def handle(self, request: GetSwipeCard) -> SwipeCard:
        self._identity_provider.require_authentication()
        swipe_card = await self._swipe_card_gateway.find_random()
        if swipe_card is None:
            message = "Not found: No more cards to show"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        return swipe_card
