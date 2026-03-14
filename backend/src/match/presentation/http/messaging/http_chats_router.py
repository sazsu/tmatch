import json
from collections.abc import AsyncGenerator
from typing import TYPE_CHECKING, Annotated
from uuid import UUID

if TYPE_CHECKING:
    import asyncio

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Body, Depends, Query
from sse_starlette.sse import EventSourceResponse
from starlette.status import HTTP_200_OK, HTTP_201_CREATED

from match import Sender, UserID
from match.modules.messaging.application.models.chat import Chat
from match.modules.messaging.application.models.pagination import Pagination
from match.modules.messaging.application.operations.commands.create_chat import CreateChat
from match.modules.messaging.application.operations.queries.get_all_chats import GetAllChats
from match.modules.messaging.domain.chat_id import ChatID
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse
from match.presentation.http.messaging.http_responses import CreateChatResponse
from match.presentation.http.sse_streaming import SSEBroker

CHATS_ROUTER = APIRouter(
    prefix="/chats",
    tags=["Messaging: Chats"],
    dependencies=[Depends(OAUTH2_SCHEME)],
)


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


@CHATS_ROUTER.post("", status_code=HTTP_201_CREATED)
@inject
async def create_chat(
    member_id: Annotated[UUID, Body(embed=True)],
    sender: FromDishka[Sender],
) -> OkResponse[CreateChatResponse]:
    chat_id = await sender.send(CreateChat(member_id=UserID(member_id)))
    return OkResponse(status=HTTP_201_CREATED, result=CreateChatResponse(chat_id=chat_id))


@CHATS_ROUTER.get("", status_code=HTTP_200_OK)
@inject
async def get_all_chats(
    pagination: Annotated[Pagination, Depends(_get_pagination)],
    sender: FromDishka[Sender],
) -> OkResponse[list[Chat]]:
    chats = await sender.send(GetAllChats(pagination=pagination))
    return OkResponse(status=HTTP_200_OK, result=chats)


@CHATS_ROUTER.get("/{chat_id}/events")
@inject
async def chat_events(
    chat_id: UUID,
    broker: FromDishka[SSEBroker],
) -> EventSourceResponse:
    return EventSourceResponse(_build_chat_sse_stream(broker, ChatID(chat_id)))
