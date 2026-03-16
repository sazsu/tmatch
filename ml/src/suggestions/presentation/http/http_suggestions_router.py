from typing import Annotated
from uuid import UUID

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Query
from starlette.status import HTTP_200_OK

from suggestions.application.operations.queries.get_recommendations import (
    GetRecommendations,
    GetRecommendationsHandler,
)
from suggestions.presentation.http.http_responses import OkResponse
from suggestions.shared.user_id import UserID

SUGGESTIONS_ROUTER = APIRouter(tags=["Suggestions"])

_DEFAULT_LIMIT = 20


@SUGGESTIONS_ROUTER.get("/suggestions/{user_id}", status_code=HTTP_200_OK)
@inject
async def get_suggestions(
    user_id: UUID,
    handler: FromDishka[GetRecommendationsHandler],
    limit: Annotated[int, Query(ge=1, le=100)] = _DEFAULT_LIMIT,
) -> OkResponse[list[UUID]]:
    result = await handler.handle(GetRecommendations(user_id=UserID(user_id), limit=limit))
    return OkResponse(status=HTTP_200_OK, result=[s.user_id for s in result])
