from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter
from fastapi.requests import Request
from sqlalchemy.ext.asyncio import AsyncSession as Connection
from sqlalchemy.sql import text
from starlette.status import HTTP_200_OK

from match.presentation.http.http_responses import OkResponse

HEALTHCHECK_ROUTER = APIRouter(tags=["Healthcheck"])


@HEALTHCHECK_ROUTER.get("/healthy", status_code=HTTP_200_OK)
@inject
async def healthy(request: Request) -> OkResponse[str]:
    return OkResponse(status=HTTP_200_OK, result="OK")


@HEALTHCHECK_ROUTER.get("/ready", status_code=HTTP_200_OK)
@inject
async def ready(connection: FromDishka[Connection]) -> OkResponse[str]:
    await connection.execute(statement=text("SELECT 1"))
    return OkResponse(status=HTTP_200_OK, result="OK")
