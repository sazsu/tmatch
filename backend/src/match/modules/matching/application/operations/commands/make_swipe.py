from dataclasses import dataclass

from match import Commiter, IdenityProvder, Publisher, Request, RequestHandler
from match.modules.matching.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.matching.domain.match_entity import MatchEntity
from match.modules.matching.domain.match_repository import MatchRepository
from match.modules.matching.domain.swipe_card_id import SwipeCardID
from match.modules.matching.domain.swipe_card_repository import SwipeCardRepository
from match.modules.matching.domain.swipe_direction import SwipeDirection
from match.modules.matching.domain.swipe_entity import SwipeEntity
from match.modules.matching.domain.swipe_repository import SwipeRepository


@dataclass(slots=True, frozen=True)
class MakeSwipe(Request[bool]):
    card_id: SwipeCardID
    direction: SwipeDirection


class MakeSwipeHandler(RequestHandler[MakeSwipe, bool]):
    def __init__(
        self,
        commiter: Commiter,
        publisher: Publisher,
        swipe_repository: SwipeRepository,
        match_repository: MatchRepository,
        swipe_card_repository: SwipeCardRepository,
        identity_provider: IdenityProvder,
    ) -> None:
        self._commiter = commiter
        self._publisher = publisher
        self._swipe_repository = swipe_repository
        self._match_repository = match_repository
        self._swipe_card_repository = swipe_card_repository
        self._identity_provider = identity_provider

    async def handle(self, request: MakeSwipe) -> bool:
        current_user_id = self._identity_provider.get_current_user_id()
        target_card = await self._swipe_card_repository.find_by_id(request.card_id)
        if target_card is None:
            message = f"Not found: SwipeCard '{request.card_id}' not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        swipe = SwipeEntity.create(
            swiper_id=current_user_id, card_id=request.card_id, direction=request.direction
        )
        await self._swipe_repository.add(swipe=swipe)  # raises ApplicationError(ALREADY_EXISTS) → 409

        for notification in swipe.raise_notifications():
            await self._publisher.publish(notification=notification)

        matched = False
        if request.direction == SwipeDirection.LIKE:
            my_card = await self._swipe_card_repository.find_by_user_id(current_user_id)
            if my_card is None:
                message = f"Not found: SwipeCard for user '{current_user_id}' not found"
                raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

            matched = await self._swipe_repository.exists_like(target_card.user_id, my_card.id)
            if matched:
                match = MatchEntity.create(request.card_id, matched_card_id=my_card.id)
                await self._match_repository.add(match=match)

                for notification in match.raise_notifications():
                    await self._publisher.publish(notification=notification)

        await self._commiter.commit()
        return matched
