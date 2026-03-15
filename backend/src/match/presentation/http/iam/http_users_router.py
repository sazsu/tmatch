from pathlib import Path
from typing import Annotated
from uuid import UUID

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Body, Depends, File, UploadFile
from starlette.status import HTTP_200_OK, HTTP_204_NO_CONTENT

from match import Sender
from match.modules.iam.application.models.user import User
from match.modules.iam.application.operations.commands.delete_logo import DeleteLogo
from match.modules.iam.application.operations.commands.update_logo import UpdateLogo
from match.modules.iam.application.operations.commands.update_user import UpdateUser
from match.modules.iam.application.operations.queries.get_current_user import GetCurrentUser
from match.modules.iam.application.operations.queries.get_user_by_id import GetUserById
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse

USERS_ROUTER = APIRouter(
    prefix="/users", tags=["IAM: Users"], dependencies=[Depends(OAUTH2_SCHEME)]
)


@USERS_ROUTER.get("/me", status_code=HTTP_200_OK)
@inject
async def get_current_user(sender: FromDishka[Sender]) -> OkResponse[User]:
    user = await sender.send(GetCurrentUser())
    return OkResponse(status=HTTP_200_OK, result=user)


@USERS_ROUTER.patch("/me", status_code=HTTP_200_OK)
@inject
async def update_user(
    request: Annotated[UpdateUser, Body()], sender: FromDishka[Sender]
) -> OkResponse[User]:
    await sender.send(request=request)
    return OkResponse(status=HTTP_200_OK, result=None)


@USERS_ROUTER.patch("/me/logo", status_code=HTTP_200_OK)
@inject
async def update_logo(
    sender: FromDishka[Sender], file: Annotated[UploadFile, File()]
) -> OkResponse[User]:
    command = UpdateLogo(
        logo=await file.read(),
        ext=Path(file.filename or "").suffix.lstrip("."),
    )
    await sender.send(request=command)
    return OkResponse(status=HTTP_200_OK, result=None)


@USERS_ROUTER.delete("/me/logo", status_code=HTTP_204_NO_CONTENT)
@inject
async def delete_logo(sender: FromDishka[Sender]) -> None:
    await sender.send(request=DeleteLogo())


@USERS_ROUTER.get("/{user_id}", status_code=HTTP_200_OK)
@inject
async def get_user_by_id(user_id: UUID, sender: FromDishka[Sender]) -> OkResponse[User]:
    user = await sender.send(GetUserById(user_id=user_id))
    return OkResponse(status=HTTP_200_OK, result=user)
