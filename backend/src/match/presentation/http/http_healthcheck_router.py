from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter
from fastapi.requests import Request
from sqlalchemy.ext.asyncio import AsyncSession as Connection
from sqlalchemy.sql import text
from starlette.status import HTTP_200_OK

from match.presentation.http.http_responses import OkResponse

HEALTHCHECK_ROUTER = APIRouter(tags=["Healthcheck"])


@HEALTHCHECK_ROUTER.get(
    "/healthy",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "Liveness check",
        "description": "Returns 200 if the application process is running. Does not check external dependencies.",  # noqa: E501
        "responses": {
            "200": {
                "description": "Application is alive",
                "content": {"application/json": {"example": {"status": 200, "result": "OK"}}},
            }
        },
    },
)
@inject
async def healthy(request: Request) -> OkResponse[str]:
    return OkResponse(status=HTTP_200_OK, result="OK")


@HEALTHCHECK_ROUTER.get(
    "/ready",
    status_code=HTTP_200_OK,
    openapi_extra={
        "summary": "Readiness check",
        "description": (
            "Returns 200 if the application is ready to serve traffic. "
            "Verifies database connectivity by executing `SELECT 1`."
        ),
        "responses": {
            "200": {
                "description": "Application is ready",
                "content": {"application/json": {"example": {"status": 200, "result": "OK"}}},
            },
            "500": {
                "description": "Database is unavailable",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 500,
                            "error": {"title": "Database connection failed", "data": None},
                            "path": "/ready",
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
async def ready(connection: FromDishka[Connection]) -> OkResponse[str]:
    await connection.execute(statement=text("SELECT 1"))
    return OkResponse(status=HTTP_200_OK, result="OK")
