from typing import Annotated

from dishka import FromDishka
from dishka.integrations.fastapi import inject
from fastapi import APIRouter, Depends, Query
from starlette.status import HTTP_200_OK

from match import Sender
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.application.operations.queries.get_swipe_stack import GetSwipeStack
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse

MATCHES_ROUTER = APIRouter(
    prefix="/matches", tags=["Matching"], dependencies=[Depends(OAUTH2_SCHEME)]
)


@MATCHES_ROUTER.get("/swipe-stack", status_code=HTTP_200_OK)
@inject
async def swipe_stack(
    sender: FromDishka[Sender], limit: Annotated[int, Query()] = 10
) -> OkResponse[list[SwipeCard]]:
    query = GetSwipeStack(limit=limit)
    cards = await sender.send(query)
    return OkResponse(status=HTTP_200_OK, result=cards)
