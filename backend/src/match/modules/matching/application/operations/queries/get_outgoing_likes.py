from dataclasses import dataclass

from match import IdenityProvder, Request, RequestHandler
from match.modules.matching.application.models.pagination import Pagination
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.application.ports.swipe_gateway import SwipeGateway


@dataclass(frozen=True, slots=True)
class GetOutgoingLikes(Request[tuple[list[SwipeCard], int]]):
    pagination: Pagination


class GetOutgoingLikesHandler(RequestHandler[GetOutgoingLikes, tuple[list[SwipeCard], int]]):
    def __init__(
        self,
        swipe_gateway: SwipeGateway,
        identity_provider: IdenityProvder,
    ) -> None:
        self._swipe_gateway = swipe_gateway
        self._identity_provider = identity_provider

    async def handle(self, request: GetOutgoingLikes) -> tuple[list[SwipeCard], int]:
        swiper_id = self._identity_provider.get_current_user_id()
        return await self._swipe_gateway.find_by_swiper(
            user_id=swiper_id, pagination=request.pagination
        )
