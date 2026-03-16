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

_USER_EXAMPLE = {
    "status": 200,
    "result": {
        "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "logo_url": "https://cdn.example.com/logos/a1b2c3d4.jpg",
        "age": 28,
        "gender": "male",
        "email": "user@example.com",
        "fullname": "Jane Doe",
        "interests": ["hiking", "photography", "cooking"],
        "city": "Moscow",
        "created_at": "2025-01-15T10:30:00+00:00",
        "updated_at": "2026-03-01T08:00:00+00:00",
    },
}

_ERR_401 = {
    "description": "Unauthenticated - bearer token missing or invalid",
    "content": {
        "application/json": {
            "example": {
                "status": 401,
                "error": {"title": "Authentication required", "data": None},
                "path": "/v1/users/me",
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
                "path": "/v1/users/me",
                "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                "timestamp": "2026-03-16T12:00:00+00:00",
            }
        }
    },
}


@USERS_ROUTER.get(
    "/me",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "Get current user",
        "description": "Returns the full profile of the currently authenticated user.",
        "responses": {
            "200": {
                "description": "Current user profile",
                "content": {"application/json": {"example": _USER_EXAMPLE}},
            },
            "401": _ERR_401,
            "500": _ERR_500,
        },
    },
)
@inject
async def get_current_user(sender: FromDishka[Sender]) -> OkResponse[User]:
    user = await sender.send(GetCurrentUser())
    return OkResponse(status=HTTP_200_OK, result=user)


@USERS_ROUTER.patch(
    "/me",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "Update current user",
        "description": "Updates editable profile fields of the currently authenticated user.",
        "responses": {
            "200": {
                "description": "User updated successfully",
                "content": {"application/json": {"example": {"status": 200, "result": None}}},
            },
            "401": _ERR_401,
            "422": {
                "description": "Validation error - one or more fields failed validation",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 422,
                            "error": {"title": "Age must be a positive integer", "data": None},
                            "path": "/v1/users/me",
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
async def update_user(
    request: Annotated[UpdateUser, Body()], sender: FromDishka[Sender]
) -> OkResponse[User]:
    await sender.send(request=request)
    return OkResponse(status=HTTP_200_OK, result=None)


@USERS_ROUTER.patch(
    "/me/logo",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "Upload profile logo",
        "description": (
            "Uploads a new profile picture for the current user. "
            "Accepted formats: JPEG, PNG, WEBP. The file is stored in object storage and the URL is saved to the user profile."  # noqa: E501
        ),
        "responses": {
            "200": {
                "description": "Logo uploaded successfully",
                "content": {"application/json": {"example": {"status": 200, "result": None}}},
            },
            "401": _ERR_401,
            "422": {
                "description": "Validation error - unsupported file format or file too large",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 422,
                            "error": {"title": "Unsupported file extension", "data": None},
                            "path": "/v1/users/me/logo",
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
async def update_logo(
    sender: FromDishka[Sender], file: Annotated[UploadFile, File()]
) -> OkResponse[User]:
    command = UpdateLogo(
        logo=await file.read(),
        ext=Path(file.filename or "").suffix.lstrip("."),
    )
    await sender.send(request=command)
    return OkResponse(status=HTTP_200_OK, result=None)


@USERS_ROUTER.delete(
    "/me/logo",
    status_code=HTTP_204_NO_CONTENT,
    openapi_extra={
        "summary": "Delete profile logo",
        "description": "Removes the current user's profile picture. The logo_url field will be set to null.",  # noqa: E501
        "responses": {
            "204": {"description": "Logo deleted successfully"},
            "401": _ERR_401,
            "500": _ERR_500,
        },
    },
)
@inject
async def delete_logo(sender: FromDishka[Sender]) -> None:
    await sender.send(request=DeleteLogo())


@USERS_ROUTER.get(
    "/{user_id}",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "Get user by ID",
        "description": "Returns the public profile of a user by their UUID.",
        "responses": {
            "200": {
                "description": "User profile found",
                "content": {"application/json": {"example": _USER_EXAMPLE}},
            },
            "401": _ERR_401,
            "404": {
                "description": "User not found",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 404,
                            "error": {
                                "title": "User with id: 'a1b2c3d4-e5f6-7890-abcd-ef1234567890' not found",  # noqa: E501
                                "data": None,
                            },
                            "path": "/v1/users/a1b2c3d4-e5f6-7890-abcd-ef1234567890",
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
async def get_user_by_id(user_id: UUID, sender: FromDishka[Sender]) -> OkResponse[User]:
    user = await sender.send(GetUserById(user_id=user_id))
    return OkResponse(status=HTTP_200_OK, result=user)
