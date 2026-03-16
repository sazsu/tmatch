from typing import Annotated
from uuid import UUID

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Body, Depends, Query
from starlette.status import HTTP_200_OK, HTTP_201_CREATED

from match import Sender
from match.modules.messaging.application.models.message import Message
from match.modules.messaging.application.models.pagination import Pagination
from match.modules.messaging.application.operations.commands.send_message import SendMessage
from match.modules.messaging.application.operations.queries.get_all_messages import (
    GetAllMessages,
)
from match.modules.messaging.domain.chat_id import ChatID
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse
from match.presentation.http.messaging.http_responses import SendMessageResponse

MESSAGES_ROUTER = APIRouter(
    prefix="/chats",
    tags=["Messaging: Messages"],
    dependencies=[Depends(OAUTH2_SCHEME)],
)

_MSG_EXAMPLE = {
    "id": "d4e5f6a7-b8c9-0123-defa-234567890123",
    "chat_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
    "owner_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "content": "Hey, how are you?",
    "created_at": "2026-03-16T12:01:00+00:00",
}

_ERR_401 = {
    "description": "Unauthenticated - bearer token missing or invalid",
    "content": {
        "application/json": {
            "example": {
                "status": 401,
                "error": {"title": "Authentication required", "data": None},
                "path": "/v1/chats/c3d4e5f6-a7b8-9012-cdef-123456789012/messages",
                "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                "timestamp": "2026-03-16T12:00:00+00:00",
            }
        }
    },
}

_ERR_403 = {
    "description": "Forbidden - user is not a member of this chat",
    "content": {
        "application/json": {
            "example": {
                "status": 403,
                "error": {"title": "Access forbidden", "data": None},
                "path": "/v1/chats/c3d4e5f6-a7b8-9012-cdef-123456789012/messages",
                "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                "timestamp": "2026-03-16T12:00:00+00:00",
            }
        }
    },
}

_ERR_404 = {
    "description": "Chat not found",
    "content": {
        "application/json": {
            "example": {
                "status": 404,
                "error": {
                    "title": "Chat with id: 'c3d4e5f6-a7b8-9012-cdef-123456789012' not found",
                    "data": None,
                },
                "path": "/v1/chats/c3d4e5f6-a7b8-9012-cdef-123456789012/messages",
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
                "path": "/v1/chats/c3d4e5f6-a7b8-9012-cdef-123456789012/messages",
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


@MESSAGES_ROUTER.post(
    "/{chat_id}/messages",
    status_code=HTTP_201_CREATED,
    openapi_extra={
        "summary": "Send a message",
        "description": "Sends a text message to the specified chat. The current user must be a member of the chat.",  # noqa: E501
        "responses": {
            "201": {
                "description": "Message sent successfully",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 201,
                            "result": {"message_id": "d4e5f6a7-b8c9-0123-defa-234567890123"},
                        }
                    }
                },
            },
            "401": _ERR_401,
            "403": _ERR_403,
            "404": _ERR_404,
            "422": {
                "description": "Validation error - message content is empty or too long",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 422,
                            "error": {
                                "title": "Message content cannot be empty",
                                "data": None,
                            },
                            "path": "/v1/chats/c3d4e5f6-a7b8-9012-cdef-123456789012/messages",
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
async def send_message(
    chat_id: UUID,
    content: Annotated[str, Body(embed=True)],
    sender: FromDishka[Sender],
) -> OkResponse[SendMessageResponse]:
    message_id = await sender.send(SendMessage(chat_id=ChatID(chat_id), content=content))
    return OkResponse(
        status=HTTP_201_CREATED, result=SendMessageResponse(message_id=message_id)
    )


@MESSAGES_ROUTER.get(
    "/{chat_id}/messages",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "List messages in a chat",
        "description": (
            "Returns a paginated list of messages in the specified chat, ordered by creation date ascending. "  # noqa: E501
            "The current user must be a member of the chat. "
            "Use `limit` (1-500, default 100) and `offset` (default 0) for pagination."
        ),
        "responses": {
            "200": {
                "description": "List of messages in the chat",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 200,
                            "result": [_MSG_EXAMPLE],
                        }
                    }
                },
            },
            "401": _ERR_401,
            "403": _ERR_403,
            "404": _ERR_404,
            "500": _ERR_500,
        },
    },
)
@inject
async def get_all_messages(
    chat_id: UUID,
    pagination: Annotated[Pagination, Depends(_get_pagination)],
    sender: FromDishka[Sender],
) -> OkResponse[list[Message]]:
    messages = await sender.send(
        GetAllMessages(chat_id=ChatID(chat_id), pagination=pagination)
    )
    return OkResponse(status=HTTP_200_OK, result=messages)
