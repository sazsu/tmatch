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


def _get_pagination(
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Pagination:
    return Pagination(limit=limit, offset=offset)


@MESSAGES_ROUTER.post("/{chat_id}/messages", status_code=HTTP_201_CREATED)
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


@MESSAGES_ROUTER.get("/{chat_id}/messages", status_code=HTTP_200_OK)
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
