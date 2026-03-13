from typing import Annotated

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Query
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from starlette.status import (
    HTTP_200_OK,
)

from match import Sender
from match.modules.iam.application.operations.commands.login_user import LoginUser
from match.modules.iam.application.operations.queries.get_access_token import GetAccessToken
from match.presentation.http.http_responses import OkResponse
from match.presentation.http.iam.http_responses import GetAccessTokenResponse, LoginUserResponse

AUTH_ROUTER = APIRouter(prefix="/auth", tags=["IAM: Auth"])


@AUTH_ROUTER.post("/login", status_code=HTTP_200_OK)
@inject
async def login(
    credentials: Annotated[HTTPBasicCredentials, Depends(HTTPBasic())],
    sender: FromDishka[Sender],
) -> OkResponse[LoginUserResponse]:
    command = LoginUser(username=credentials.username, password=credentials.password)
    access_token, refresh_token = await sender.send(command)
    response = LoginUserResponse(access_token=access_token, refresh_token=refresh_token)
    return OkResponse(status=HTTP_200_OK, result=response)


@AUTH_ROUTER.post("/token", status_code=HTTP_200_OK)
@inject
async def get_access_token(
    refresh_token: Annotated[str, Query(alias="refresh_token")],
    sender: FromDishka[Sender],
) -> OkResponse[GetAccessTokenResponse]:
    query = GetAccessToken(refresh_token=refresh_token)
    access_token = await sender.send(query)
    response = GetAccessTokenResponse(access_token=access_token)
    return OkResponse(status=HTTP_200_OK, result=response)
