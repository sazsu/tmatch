from dataclasses import dataclass

from match import IdenityProvder, Request, RequestHandler
from match.modules.matching.application.models.pagination import Pagination
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.application.ports.match_gateway import MatchGateway


@dataclass(frozen=True, slots=True)
class GetMatches(Request[tuple[list[SwipeCard], int]]):
    pagination: Pagination


class GetMatchesHandler(RequestHandler[GetMatches, tuple[list[SwipeCard], int]]):
    def __init__(
        self,
        match_gateway: MatchGateway,
        identity_provider: IdenityProvder,
    ) -> None:
        self._match_gateway = match_gateway
        self._identity_provider = identity_provider

    async def handle(self, request: GetMatches) -> tuple[list[SwipeCard], int]:
        current_user_id = self._identity_provider.get_current_user_id()
        return await self._match_gateway.find_all(
            user_id=current_user_id,
            pagination=request.pagination,
        )
