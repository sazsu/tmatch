from typing import Annotated

from dishka import FromDishka
from dishka.integrations.fastapi import inject
from fastapi import APIRouter, Body, Depends
from starlette.status import HTTP_201_CREATED

from match import ComplaintID, Sender
from match.modules.moderation.application.operations.commands.file_complaint import (
    FileComplaint,
)
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse

COMPLAINTS_TABLE = APIRouter(
    prefix="/complaints",
    tags=["Moderation: Complaints"],
    dependencies=[Depends(OAUTH2_SCHEME)],
)


@COMPLAINTS_TABLE.post("", status_code=HTTP_201_CREATED)
@inject
async def file_complaint(
    command: Annotated[FileComplaint, Body()], sender: FromDishka[Sender]
) -> OkResponse[ComplaintID]:
    complaint_id = await sender.send(command)
    return OkResponse(status=HTTP_201_CREATED, result=complaint_id)
