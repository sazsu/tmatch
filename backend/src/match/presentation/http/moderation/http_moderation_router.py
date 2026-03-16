from typing import Annotated

from dishka import FromDishka
from dishka.integrations.fastapi import inject
from fastapi import APIRouter, Body, Depends
from starlette.status import HTTP_201_CREATED

from match import Sender
from match.modules.moderation.application.operations.file_complaint import (
    FileComplaint,
)
from match.modules.moderation.domain.complaint_id import ComplaintID
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse

COMPLAINTS_ROUTER = APIRouter(
    prefix="/complaints",
    tags=["Moderation: Complaints"],
    dependencies=[Depends(OAUTH2_SCHEME)],
)


@COMPLAINTS_ROUTER.post(
    "",
    status_code=HTTP_201_CREATED,
    openapi_extra={
        "summary": "File a complaint",
        "description": (
            "Submits a complaint against another user. "
            "When `reason` is `other`, the `message` field is required. "
            "A notification is published after the complaint is persisted."
        ),
        "responses": {
            "201": {
                "description": "Complaint filed successfully",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 201,
                            "result": "e5f6a7b8-c9d0-1234-efab-345678901234",
                        }
                    }
                },
            },
            "401": {
                "description": "Unauthenticated - bearer token missing or invalid",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 401,
                            "error": {"title": "Authentication required", "data": None},
                            "path": "/v1/complaints",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "404": {
                "description": "The user being reported does not exist",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 404,
                            "error": {
                                "title": "User with id: 'a1b2c3d4-e5f6-7890-abcd-ef1234567890' not found",  # noqa: E501
                                "data": None,
                            },
                            "path": "/v1/complaints",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "409": {
                "description": "Complaint already exists against this user",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 409,
                            "error": {
                                "title": "Complaint already filed against this user",
                                "data": None,
                            },
                            "path": "/v1/complaints",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "422": {
                "description": "Validation error - `message` is required when `reason` is `other`",  # noqa: E501
                "content": {
                    "application/json": {
                        "example": {
                            "status": 422,
                            "error": {
                                "title": "Message is required when reason is 'other'",
                                "data": None,
                            },
                            "path": "/v1/complaints",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "500": {
                "description": "Internal server error",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 500,
                            "error": {"title": "An unexpected error occurred", "data": None},
                            "path": "/v1/complaints",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
        },
    },
)
@inject
async def file_complaint(
    command: Annotated[FileComplaint, Body()], sender: FromDishka[Sender]
) -> OkResponse[ComplaintID]:
    complaint_id = await sender.send(command)
    return OkResponse(status=HTTP_201_CREATED, result=complaint_id)
