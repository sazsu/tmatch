from typing import Annotated

from dishka import FromDishka
from dishka.integrations.fastapi import inject
from fastapi import APIRouter, Body, Depends, Query
from starlette.status import HTTP_200_OK, HTTP_201_CREATED

from match import Sender
from match.modules.matching.application.models.pagination import Pagination
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.application.operations.commands.make_swipe import MakeSwipe
from match.modules.matching.application.operations.queries.get_incoming_likes import (
    GetIncomingLikes,
)
from match.modules.matching.application.operations.queries.get_outgoing_likes import (
    GetOutgoingLikes,
)
from match.modules.matching.application.operations.queries.get_viewed_cards import (
    GetViewedCards,
)
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse, PaginatedResult
from match.presentation.http.matching.http_responses import MakeSwipeResponse

SWIPES_ROUTER = APIRouter(
    prefix="/swipes", tags=["Swipes"], dependencies=[Depends(OAUTH2_SCHEME)]
)


def _get_pagination(
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Pagination:
    return Pagination(limit=limit, offset=offset)


@SWIPES_ROUTER.get("", status_code=HTTP_200_OK)
@inject
async def get_viewed_cards(
    pagination: Annotated[Pagination, Depends(_get_pagination)],
    sender: FromDishka[Sender],
) -> OkResponse[PaginatedResult[SwipeCard]]:
    cards, total = await sender.send(GetViewedCards(pagination=pagination))
    return OkResponse(status=HTTP_200_OK, result=PaginatedResult(items=cards, total=total))


@SWIPES_ROUTER.post("", status_code=HTTP_201_CREATED)
@inject
async def make_swipe(
    command: Annotated[MakeSwipe, Body()],
    sender: FromDishka[Sender],
) -> OkResponse[MakeSwipeResponse]:
    matched = await sender.send(request=command)
    response = MakeSwipeResponse(matched=matched)
    return OkResponse(status=HTTP_201_CREATED, result=response)


@SWIPES_ROUTER.get("/outgoing", status_code=HTTP_200_OK)
@inject
async def get_outgoing_likes(
    pagination: Annotated[Pagination, Depends(_get_pagination)],
    sender: FromDishka[Sender],
) -> OkResponse[PaginatedResult[SwipeCard]]:
    cards, total = await sender.send(GetOutgoingLikes(pagination=pagination))
    return OkResponse(status=HTTP_200_OK, result=PaginatedResult(items=cards, total=total))


@SWIPES_ROUTER.get("/incoming", status_code=HTTP_200_OK)
@inject
async def get_incoming_likes(
    pagination: Annotated[Pagination, Depends(_get_pagination)],
    sender: FromDishka[Sender],
) -> OkResponse[PaginatedResult[SwipeCard]]:
    cards, total = await sender.send(GetIncomingLikes(pagination=pagination))
    return OkResponse(status=HTTP_200_OK, result=PaginatedResult(items=cards, total=total))
