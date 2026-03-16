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

_CARD_EXAMPLE = {
    "status": 200,
    "result": {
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
    },
}

_ERR_401 = {
    "description": "Unauthenticated - bearer token missing or invalid",
    "content": {
        "application/json": {
            "example": {
                "status": 401,
                "error": {"title": "Authentication required", "data": None},
                "path": "/v1/cards/random",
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
                "path": "/v1/cards/random",
                "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                "timestamp": "2026-03-16T12:00:00+00:00",
            }
        }
    },
}


@CARDS_ROUTER.get(
    "/random",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "Get a random swipe card",
        "description": (
            "Returns a random user card for the current user to swipe on. "
            "Already-viewed and already-matched cards are excluded."
        ),
        "responses": {
            "200": {
                "description": "A random swipe card",
                "content": {"application/json": {"example": _CARD_EXAMPLE}},
            },
            "401": _ERR_401,
            "403": {
                "description": "Forbidden - insufficient permissions",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 403,
                            "error": {"title": "Access forbidden", "data": None},
                            "path": "/v1/cards/random",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "404": {
                "description": "No cards available for this user",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 404,
                            "error": {"title": "No swipe cards available", "data": None},
                            "path": "/v1/cards/random",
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
async def get_random_card(sender: FromDishka[Sender]) -> OkResponse[SwipeCard]:
    card = await sender.send(GetSwipeCard())
    return OkResponse(status=HTTP_200_OK, result=card)
