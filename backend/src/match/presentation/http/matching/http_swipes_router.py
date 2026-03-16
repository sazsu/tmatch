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
                "path": "/v1/swipes",
                "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                "timestamp": "2026-03-16T12:00:00+00:00",
            }
        }
    },
}

_ERR_403 = {
    "description": "Forbidden - insufficient permissions",
    "content": {
        "application/json": {
            "example": {
                "status": 403,
                "error": {"title": "Access forbidden", "data": None},
                "path": "/v1/swipes",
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
                "path": "/v1/swipes",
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


@SWIPES_ROUTER.get(
    "",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "List viewed cards",
        "description": (
            "Returns a paginated list of cards the current user has already swiped on (both liked and passed). "  # noqa: E501
            "Use `limit` (1-500, default 100) and `offset` (default 0) for pagination."
        ),
        "responses": {
            "200": {
                "description": "Paginated list of viewed swipe cards",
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
            "403": _ERR_403,
            "500": _ERR_500,
        },
    },
)
@inject
async def get_viewed_cards(
    pagination: Annotated[Pagination, Depends(_get_pagination)],
    sender: FromDishka[Sender],
) -> OkResponse[PaginatedResult[SwipeCard]]:
    cards, total = await sender.send(GetViewedCards(pagination=pagination))
    return OkResponse(status=HTTP_200_OK, result=PaginatedResult(items=cards, total=total))


@SWIPES_ROUTER.post(
    "",
    status_code=HTTP_201_CREATED,
    openapi_extra={
        "summary": "Make a swipe",
        "description": (
            "Records a like or pass on a swipe card. If both users have liked each other, "
            "`matched` will be `true` and a new match is created."
        ),
        "responses": {
            "201": {
                "description": "Swipe recorded successfully",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 201,
                            "result": {"matched": True},
                        }
                    }
                },
            },
            "401": _ERR_401,
            "403": _ERR_403,
            "404": {
                "description": "Swipe card not found",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 404,
                            "error": {
                                "title": "Card with id: 'b2c3d4e5-f6a7-8901-bcde-f12345678901' not found",  # noqa: E501
                                "data": None,
                            },
                            "path": "/v1/swipes",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "409": {
                "description": "Already swiped on this card",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 409,
                            "error": {
                                "title": "Swipe already exists for this card",
                                "data": None,
                            },
                            "path": "/v1/swipes",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "422": {
                "description": "Validation error - invalid request body",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 422,
                            "error": {"title": "Invalid swipe direction", "data": None},
                            "path": "/v1/swipes",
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
async def make_swipe(
    command: Annotated[MakeSwipe, Body()],
    sender: FromDishka[Sender],
) -> OkResponse[MakeSwipeResponse]:
    matched = await sender.send(request=command)
    response = MakeSwipeResponse(matched=matched)
    return OkResponse(status=HTTP_201_CREATED, result=response)


@SWIPES_ROUTER.get(
    "/outgoing",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "List outgoing likes",
        "description": (
            "Returns a paginated list of cards the current user has liked (outgoing likes). "
            "Use `limit` (1-500, default 100) and `offset` (default 0) for pagination."
        ),
        "responses": {
            "200": {
                "description": "Paginated list of outgoing liked cards",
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
            "403": _ERR_403,
            "500": _ERR_500,
        },
    },
)
@inject
async def get_outgoing_likes(
    pagination: Annotated[Pagination, Depends(_get_pagination)],
    sender: FromDishka[Sender],
) -> OkResponse[PaginatedResult[SwipeCard]]:
    cards, total = await sender.send(GetOutgoingLikes(pagination=pagination))
    return OkResponse(status=HTTP_200_OK, result=PaginatedResult(items=cards, total=total))


@SWIPES_ROUTER.get(
    "/incoming",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "List incoming likes",
        "description": (
            "Returns a paginated list of cards that have liked the current user (incoming likes). "  # noqa: E501
            "Use `limit` (1-500, default 100) and `offset` (default 0) for pagination."
        ),
        "responses": {
            "200": {
                "description": "Paginated list of users who liked the current user",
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
            "403": _ERR_403,
            "500": _ERR_500,
        },
    },
)
@inject
async def get_incoming_likes(
    pagination: Annotated[Pagination, Depends(_get_pagination)],
    sender: FromDishka[Sender],
) -> OkResponse[PaginatedResult[SwipeCard]]:
    cards, total = await sender.send(GetIncomingLikes(pagination=pagination))
    return OkResponse(status=HTTP_200_OK, result=PaginatedResult(items=cards, total=total))
