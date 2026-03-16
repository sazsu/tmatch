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

_CARD = {
    "id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
    "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "gender": "female",
    "age": 25,
    "logo_url": "https://cdn.example.com/logos/b2c3d4e5.jpg",
    "fullname": "Anna Smith",
    "interests": ["yoga", "travel", "music"],
    "city": "Saint Petersburg",
    "created_at": "2025-06-10T09:00:00+00:00",
    "updated_at": "2026-02-20T15:30:00+00:00",
}

_ERR_401 = {
    "description": "Unauthenticated - bearer token missing or invalid",
    "content": {
        "application/json": {
            "example": {
                "status": 401,
                "error": {"title": "Authentication required", "data": None},
                "path": "/v1/matches",
                "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                "timestamp": "2026-03-16T12:00:00+00:00",
            }
        }
    },
}

_ERR_500 = {
    "description": "Internal server error",
    "content": {
        "application/json": {
            "example": {
                "status": 500,
                "error": {"title": "An unexpected error occurred", "data": None},
                "path": "/v1/matches",
                "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                "timestamp": "2026-03-16T12:00:00+00:00",
            }
        }
    },
}


def _get_pagination(
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Pagination:
    return Pagination(limit=limit, offset=offset)


@MATCHES_ROUTER.get(
    "",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "List matches",
        "description": (
            "Returns a paginated list of matched user cards - users who have mutually liked each other. "  # noqa: E501
            "Use `limit` (1-500, default 100) and `offset` (default 0) for pagination."
        ),
        "responses": {
            "200": {
                "description": "Paginated list of matched user cards",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 200,
                            "result": {"items": [_CARD], "total": 1},
                        }
                    }
                },
            },
            "401": _ERR_401,
            "403": {
                "description": "Forbidden - insufficient permissions",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 403,
                            "error": {"title": "Access forbidden", "data": None},
                            "path": "/v1/matches",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "500": _ERR_500,
        },
    },
)
@inject
async def get_matches(
    pagination: Annotated[Pagination, Depends(_get_pagination)],
    sender: FromDishka[Sender],
) -> OkResponse[PaginatedResult[SwipeCard]]:
    cards, total = await sender.send(GetMatches(pagination=pagination))
    return OkResponse(status=HTTP_200_OK, result=PaginatedResult(items=cards, total=total))
