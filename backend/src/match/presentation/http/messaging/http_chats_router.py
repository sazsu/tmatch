import json
from collections.abc import AsyncGenerator
from typing import TYPE_CHECKING, Annotated
from uuid import UUID

if TYPE_CHECKING:
    import asyncio

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Query
from sse_starlette.sse import EventSourceResponse
from starlette.status import HTTP_200_OK

from match import Sender
from match.modules.messaging.application.models.chat import Chat
from match.modules.messaging.application.models.pagination import Pagination
from match.modules.messaging.application.operations.queries.get_all_chats import GetAllChats
from match.modules.messaging.domain.chat_id import ChatID
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse
from match.presentation.http.sse_streaming import SSEBroker

CHATS_ROUTER = APIRouter(
    prefix="/chats",
    tags=["Messaging: Chats"],
    dependencies=[Depends(OAUTH2_SCHEME)],
)

_CHAT_EXAMPLE = {
    "id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
    "chat_owner": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "chat_member": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
    "created_at": "2026-01-20T14:00:00+00:00",
}

_ERR_401 = {
    "description": "Unauthenticated - bearer token missing or invalid",
    "content": {
        "application/json": {
            "example": {
                "status": 401,
                "error": {"title": "Authentication required", "data": None},
                "path": "/v1/chats",
                "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                "timestamp": "2026-03-16T12:00:00+00:00",
            }
        }
    },
}

_ERR_403 = {
    "description": "Forbidden - user is not a member of the requested chat",
    "content": {
        "application/json": {
            "example": {
                "status": 403,
                "error": {"title": "Access forbidden", "data": None},
                "path": "/v1/chats/c3d4e5f6-a7b8-9012-cdef-123456789012",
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
                "path": "/v1/chats",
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


async def _build_chat_sse_stream(
    broker: SSEBroker,
    chat_id: ChatID,
) -> AsyncGenerator[dict[str, str], None]:
    queue: asyncio.Queue[dict[str, str]] = broker.subscribe(chat_id)
    try:
        while True:
            data: dict[str, str] = await queue.get()
            yield {"event": "message", "data": json.dumps(data, default=str)}
    finally:
        broker.unsubscribe(chat_id, queue)


@CHATS_ROUTER.get(
    "",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "List all chats",
        "description": (
            "Returns a list of all chats the current user participates in, ordered by creation date descending. "  # noqa: E501
            "Use `limit` (1-500, default 100) and `offset` (default 0) for pagination."
        ),
        "responses": {
            "200": {
                "description": "List of chats for the current user",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 200,
                            "result": [_CHAT_EXAMPLE],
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
async def get_all_chats(
    pagination: Annotated[Pagination, Depends(_get_pagination)],
    sender: FromDishka[Sender],
) -> OkResponse[list[Chat]]:
    chats = await sender.send(GetAllChats(pagination=pagination))
    return OkResponse(status=HTTP_200_OK, result=chats)


@CHATS_ROUTER.get(
    "/{chat_id}/events",
    openapi_extra={
        "summary": "Subscribe to chat events (SSE)",
        "description": (
            "Opens a Server-Sent Events (SSE) stream for real-time message updates in a chat. "
            "The client receives `message` events with JSON-encoded message payloads. "
            "The connection stays open until the client disconnects. "
            "Set `Accept: text/event-stream` in the request headers."
        ),
        "responses": {
            "200": {
                "description": "SSE stream established - events are pushed as `message` events",  # noqa: E501
                "content": {
                    "text/event-stream": {
                        "example": (
                            "event: message\n"
                            'data: {"id": "d4e5f6a7-b8c9-0123-defa-234567890123", '
                            '"content": "Hello!", '
                            '"owner_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890", '
                            '"created_at": "2026-03-16T12:01:00+00:00"}\n\n'
                        )
                    }
                },
            },
            "401": _ERR_401,
            "403": _ERR_403,
            "404": {
                "description": "Chat not found",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 404,
                            "error": {
                                "title": "Chat with id: 'c3d4e5f6-a7b8-9012-cdef-123456789012' not found",  # noqa: E501
                                "data": None,
                            },
                            "path": "/v1/chats/c3d4e5f6-a7b8-9012-cdef-123456789012/events",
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
async def chat_events(
    chat_id: UUID,
    broker: FromDishka[SSEBroker],
) -> EventSourceResponse:
    return EventSourceResponse(_build_chat_sse_stream(broker, ChatID(chat_id)))
