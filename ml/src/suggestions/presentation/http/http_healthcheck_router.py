from dishka.integrations.fastapi import inject
from fastapi import APIRouter
from fastapi.requests import Request
from starlette.status import HTTP_200_OK

from suggestions.presentation.http.http_responses import OkResponse

HEALTHCHECK_ROUTER = APIRouter(tags=["Healthcheck"])


@HEALTHCHECK_ROUTER.get("/healthy", status_code=HTTP_200_OK)
@inject
async def healthy(request: Request) -> OkResponse[str]:
    return OkResponse(status=HTTP_200_OK, result="OK")
