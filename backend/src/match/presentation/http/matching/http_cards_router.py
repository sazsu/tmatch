from dishka import FromDishka
from dishka.integrations.fastapi import inject
from fastapi import APIRouter, Depends
from starlette.status import HTTP_200_OK

from match import Sender
from match.modules.matching.application.models.swipe_card import SwipeCard
from match.modules.matching.application.operations.queries.get_swipe_card import GetSwipeCard
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse

CARDS_ROUTER = APIRouter(
    prefix="/cards", tags=["Cards"], dependencies=[Depends(OAUTH2_SCHEME)]
)


@CARDS_ROUTER.get("/random", status_code=HTTP_200_OK)
@inject
async def get_random_card(sender: FromDishka[Sender]) -> OkResponse[SwipeCard]:
    card = await sender.send(GetSwipeCard())
    return OkResponse(status=HTTP_200_OK, result=card)
