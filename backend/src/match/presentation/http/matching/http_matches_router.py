from typing import Annotated

from dishka import FromDishka
from dishka.integrations.fastapi import inject
from fastapi import APIRouter, Depends, Query
from starlette.status import HTTP_200_OK

from match import Sender
from match.modules.matching.application.models.pagination import Pagination
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.application.operations.queries.get_matches import GetMatches
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse, PaginatedResult

MATCHES_ROUTER = APIRouter(
    prefix="/matches", tags=["Matches"], dependencies=[Depends(OAUTH2_SCHEME)]
)


def _get_pagination(
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Pagination:
    return Pagination(limit=limit, offset=offset)


@MATCHES_ROUTER.get("", status_code=HTTP_200_OK)
@inject
async def get_matches(
    pagination: Annotated[Pagination, Depends(_get_pagination)],
    sender: FromDishka[Sender],
) -> OkResponse[PaginatedResult[SwipeCard]]:
    cards, total = await sender.send(GetMatches(pagination=pagination))
    return OkResponse(status=HTTP_200_OK, result=PaginatedResult(items=cards, total=total))
