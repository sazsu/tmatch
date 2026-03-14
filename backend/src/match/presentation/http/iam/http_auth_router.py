from typing import Annotated
from os import environ

from authlib.integrations.starlette_client import OAuth
from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Query, Request
from fastapi.responses import RedirectResponse
from starlette.status import HTTP_200_OK, HTTP_307_TEMPORARY_REDIRECT

from match import Sender
from match.modules.iam.application.operations.commands.login_user import LoginUser
from match.modules.iam.application.operations.queries.get_access_token import GetAccessToken
from match.presentation.http.http_responses import OkResponse
from match.presentation.http.iam.http_responses import (
    GetAccessTokenResponse,
    LoginUserResponse,
)

AUTH_ROUTER = APIRouter(prefix="/auth", tags=["IAM: Auth"])


@AUTH_ROUTER.get("/google/login", status_code=HTTP_307_TEMPORARY_REDIRECT)
@inject
async def login_by_google(request: Request, oauth: FromDishka[OAuth]) -> RedirectResponse:
    backend_url = environ.get("BACKEND_URL", str(request.base_url).rstrip("/"))
    redirect_uri = f"{backend_url}/v1/auth/google/callback"
    response: RedirectResponse = await oauth.google.authorize_redirect(request, redirect_uri)
    return response


@AUTH_ROUTER.get("/yandex/login", status_code=HTTP_307_TEMPORARY_REDIRECT)
@inject
async def login_by_yandex(request: Request, oauth: FromDishka[OAuth]) -> RedirectResponse:
    backend_url = environ.get("BACKEND_URL", str(request.base_url).rstrip("/"))
    redirect_uri = f"{backend_url}/v1/auth/google/callback"
    response: RedirectResponse = await oauth.yandex.authorize_redirect(request, redirect_uri)
    return response


@AUTH_ROUTER.get("/github/login", status_code=HTTP_307_TEMPORARY_REDIRECT)
@inject
async def login_by_github(request: Request, oauth: FromDishka[OAuth]) -> RedirectResponse:
    backend_url = environ.get("BACKEND_URL", str(request.base_url).rstrip("/"))
    redirect_uri = f"{backend_url}/v1/auth/google/callback"
    response: RedirectResponse = await oauth.github.authorize_redirect(request, redirect_uri)
    return response


@AUTH_ROUTER.get("/google/callback", status_code=HTTP_307_TEMPORARY_REDIRECT)
@inject
async def get_google_callback(
    request: Request, oauth: FromDishka[OAuth], sender: FromDishka[Sender], 
) -> OkResponse[LoginUserResponse]:
    token = await oauth.google.authorize_access_token(request)
    userinfo = await oauth.google.userinfo(token=token)
    command = LoginUser(oauth_account_id=userinfo.get("sub"), email=userinfo.get("email"))
    access_token, refresh_token = await sender.send(request=command)
    frontend_url = environ.get("FRONTEND_URL", "http://localhost:3000")
    return RedirectResponse(
        status_code=HTTP_307_TEMPORARY_REDIRECT,
        url=f"{frontend_url}/#access_token={access_token}&refresh_token={refresh_token}",
    )


@AUTH_ROUTER.get("/yandex/callback", status_code=HTTP_307_TEMPORARY_REDIRECT)
@inject
async def get_yandex_callback(
    request: Request, oauth: FromDishka[OAuth], sender: FromDishka[Sender]
) -> RedirectResponse:
    token = await oauth.yandex.authorize_access_token(request)
    userinfo = await oauth.yandex.userinfo(token=token)
    command = LoginUser(oauth_account_id=userinfo.get("id"), email=userinfo.get("email"))
    access_token, refresh_token = await sender.send(request=command)
    frontend_url = environ.get("FRONTEND_URL", "http://localhost:3000")
    return RedirectResponse(
        status_code=HTTP_307_TEMPORARY_REDIRECT,
        url=f"{frontend_url}/#access_token={access_token}&refresh_token={refresh_token}",
    )


@AUTH_ROUTER.get("/github/callback", status_code=HTTP_307_TEMPORARY_REDIRECT)
@inject
async def get_github_callback(
    request: Request, oauth: FromDishka[OAuth], sender: FromDishka[Sender]
) -> RedirectResponse:
    token = await oauth.github.authorize_access_token(request)
    user = (await oauth.github.get("user", token=token)).json()
    emails = (await oauth.github.get("user/emails", token=token)).json()
    email = next((e["email"] for e in emails if e["primary"]), None)
    command = LoginUser(oauth_account_id=str(user.get("id")), email=email)
    access_token, refresh_token = await sender.send(request=command)
    frontend_url = environ.get("FRONTEND_URL", "http://localhost:3000")
    return RedirectResponse(
        status_code=HTTP_307_TEMPORARY_REDIRECT,
        url=f"{frontend_url}/#access_token={access_token}&refresh_token={refresh_token}",
    )


@AUTH_ROUTER.post("/token", status_code=HTTP_200_OK)
@inject
async def get_new_access_token(
    refresh_token: Annotated[str, Query()], sender: FromDishka[Sender]
) -> OkResponse[GetAccessTokenResponse]:
    command = GetAccessToken(refresh_token=refresh_token)
    access_token = await sender.send(command)
    content = GetAccessTokenResponse(access_token=access_token)
    return OkResponse(status=HTTP_200_OK, result=content)
