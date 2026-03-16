from os import environ
from typing import Annotated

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
)

AUTH_ROUTER = APIRouter(prefix="/auth", tags=["IAM: Auth"])

_ERR_500 = {
    "description": "Internal server error",
    "content": {
        "application/json": {
            "example": {
                "status": 500,
                "error": {"title": "An unexpected error occurred", "data": None},
                "path": "/v1/auth/token",
                "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                "timestamp": "2026-03-16T12:00:00+00:00",
            }
        }
    },
}


@AUTH_ROUTER.get(
    "/google/login",
    status_code=HTTP_307_TEMPORARY_REDIRECT,
    openapi_extra={
        "summary": "Login with Google",
        "description": "Initiates the Google OAuth2 authorization flow. Redirects the user to the Google consent screen.",  # noqa: E501
        "responses": {
            "307": {"description": "Redirect to Google OAuth2 authorization URL"},
            "500": _ERR_500,
        },
    },
)
@inject
async def login_by_google(request: Request, oauth: FromDishka[OAuth]) -> RedirectResponse:
    backend_url = environ.get("BACKEND_URL", str(request.base_url).rstrip("/"))
    redirect_uri = f"{backend_url}/v1/auth/google/callback"
    response: RedirectResponse = await oauth.google.authorize_redirect(request, redirect_uri)
    return response


@AUTH_ROUTER.get(
    "/yandex/login",
    status_code=HTTP_307_TEMPORARY_REDIRECT,
    openapi_extra={
        "summary": "Login with Yandex",
        "description": "Initiates the Yandex OAuth2 authorization flow. Redirects the user to the Yandex consent screen.",  # noqa: E501
        "responses": {
            "307": {"description": "Redirect to Yandex OAuth2 authorization URL"},
            "500": _ERR_500,
        },
    },
)
@inject
async def login_by_yandex(request: Request, oauth: FromDishka[OAuth]) -> RedirectResponse:
    backend_url = environ.get("BACKEND_URL", str(request.base_url).rstrip("/"))
    redirect_uri = f"{backend_url}/v1/auth/yandex/callback"
    response: RedirectResponse = await oauth.yandex.authorize_redirect(request, redirect_uri)
    return response


@AUTH_ROUTER.get(
    "/github/login",
    status_code=HTTP_307_TEMPORARY_REDIRECT,
    openapi_extra={
        "summary": "Login with GitHub",
        "description": "Initiates the GitHub OAuth2 authorization flow. Redirects the user to the GitHub consent screen.",  # noqa: E501
        "responses": {
            "307": {"description": "Redirect to GitHub OAuth2 authorization URL"},
            "500": _ERR_500,
        },
    },
)
@inject
async def login_by_github(request: Request, oauth: FromDishka[OAuth]) -> RedirectResponse:
    backend_url = environ.get("BACKEND_URL", str(request.base_url).rstrip("/"))
    redirect_uri = f"{backend_url}/v1/auth/github/callback"
    response: RedirectResponse = await oauth.github.authorize_redirect(request, redirect_uri)
    return response


@AUTH_ROUTER.get(
    "/google/callback",
    status_code=HTTP_307_TEMPORARY_REDIRECT,
    openapi_extra={
        "summary": "Google OAuth2 callback",
        "description": (
            "Handles the Google OAuth2 callback. Exchanges the authorization code for tokens, "
            "creates or logs in the user, then redirects to the frontend with access and refresh tokens "  # noqa: E501
            "in the URL fragment (`#access_token=...&refresh_token=...`)."
        ),
        "responses": {
            "307": {
                "description": "Redirect to frontend with access_token and refresh_token in the URL fragment"  # noqa: E501
            },
            "500": _ERR_500,
        },
    },
)
@inject
async def get_google_callback(
    request: Request,
    oauth: FromDishka[OAuth],
    sender: FromDishka[Sender],
) -> RedirectResponse:
    token = await oauth.google.authorize_access_token(request)
    userinfo = await oauth.google.userinfo(token=token)
    command = LoginUser(oauth_account_id=userinfo.get("sub"), email=userinfo.get("email"))
    access_token, refresh_token = await sender.send(request=command)
    frontend_url = environ.get("FRONTEND_URL", "http://localhost:3000")
    return RedirectResponse(
        status_code=HTTP_307_TEMPORARY_REDIRECT,
        url=f"{frontend_url}/#access_token={access_token}&refresh_token={refresh_token}",
    )


@AUTH_ROUTER.get(
    "/yandex/callback",
    status_code=HTTP_307_TEMPORARY_REDIRECT,
    openapi_extra={
        "summary": "Yandex OAuth2 callback",
        "description": (
            "Handles the Yandex OAuth2 callback. Exchanges the authorization code for tokens, "
            "creates or logs in the user, then redirects to the frontend with access and refresh tokens "  # noqa: E501
            "in the URL fragment (`#access_token=...&refresh_token=...`)."
        ),
        "responses": {
            "307": {
                "description": "Redirect to frontend with access_token and refresh_token in the URL fragment"  # noqa: E501
            },
            "500": _ERR_500,
        },
    },
)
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


@AUTH_ROUTER.get(
    "/github/callback",
    status_code=HTTP_307_TEMPORARY_REDIRECT,
    openapi_extra={
        "summary": "GitHub OAuth2 callback",
        "description": (
            "Handles the GitHub OAuth2 callback. Exchanges the authorization code for tokens, "
            "creates or logs in the user, then redirects to the frontend with access and refresh tokens "  # noqa: E501
            "in the URL fragment (`#access_token=...&refresh_token=...`)."
        ),
        "responses": {
            "307": {
                "description": "Redirect to frontend with access_token and refresh_token in the URL fragment"  # noqa: E501
            },
            "500": _ERR_500,
        },
    },
)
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


@AUTH_ROUTER.post(
    "/token",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "Refresh access token",
        "description": "Issues a new short-lived access token in exchange for a valid refresh token.",  # noqa: E501
        "responses": {
            "200": {
                "description": "New access token issued successfully",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 200,
                            "result": {
                                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"  # noqa: E501
                            },
                        }
                    }
                },
            },
            "401": {
                "description": "Refresh token is invalid or has expired",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 401,
                            "error": {
                                "title": "Refresh token is invalid or has expired",
                                "data": None,
                            },
                            "path": "/v1/auth/token",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "404": {
                "description": "User associated with the refresh token no longer exists",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 404,
                            "error": {"title": "User not found", "data": None},
                            "path": "/v1/auth/token",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "422": {
                "description": "Refresh token query parameter is missing or malformed",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 422,
                            "error": {
                                "title": "refresh_token query parameter is required",
                                "data": None,
                            },
                            "path": "/v1/auth/token",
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
async def get_new_access_token(
    refresh_token: Annotated[str, Query()], sender: FromDishka[Sender]
) -> OkResponse[GetAccessTokenResponse]:
    command = GetAccessToken(refresh_token=refresh_token)
    access_token = await sender.send(command)
    content = GetAccessTokenResponse(access_token=access_token)
    return OkResponse(status=HTTP_200_OK, result=content)
