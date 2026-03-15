from dataclasses import dataclass

from match import IdenityProvder, Request, RequestHandler
from match.modules.matching.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.matching.application.models.pagination import Pagination
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.application.ports.swipe_card_gateway import SwipeCardGateway
from match.modules.matching.application.ports.swipe_gateway import SwipeGateway
from match.modules.matching.domain.swipe_card_repository import SwipeCardRepository


@dataclass(frozen=True, slots=True)
class GetIncomingLikes(Request[tuple[list[SwipeCard], int]]):
    pagination: Pagination


class GetIncomingLikesHandler(RequestHandler[GetIncomingLikes, tuple[list[SwipeCard], int]]):
    def __init__(
        self,
        swipe_gateway: SwipeGateway,
        swipe_card_gateway: SwipeCardGateway,
        identity_provider: IdenityProvder,
        swipe_card_repository: SwipeCardRepository,
    ) -> None:
        self._swipe_gateway = swipe_gateway
        self._swipe_card_gateway = swipe_card_gateway
        self._identity_provider = identity_provider
        self._swipe_card_repository = swipe_card_repository

    async def handle(self, request: GetIncomingLikes) -> tuple[list[SwipeCard], int]:
        current_user_id = self._identity_provider.get_current_user_id()
        my_card = await self._swipe_card_repository.find_by_user_id(current_user_id)
        if my_card is None:
            message = f"SwipeCard for user '{current_user_id}' not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        return await self._swipe_gateway.find_by_card(
            swipe_card_id=my_card.id, pagination=request.pagination
        )
