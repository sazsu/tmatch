from dataclasses import asdict
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from starlette.types import ExceptionHandler

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.status import HTTP_500_INTERNAL_SERVER_ERROR

from suggestions.presentation.http.http_responses import ErrorData, ErrorResponse


async def unexpected_error_handler(request: Request, exc: Exception) -> JSONResponse:
    error: ErrorResponse = ErrorResponse(
        status=HTTP_500_INTERNAL_SERVER_ERROR,
        error=ErrorData(title="Unexpected error occured", data=None),
        path=request.url.path,
    )
    return JSONResponse(content=asdict(error), status_code=HTTP_500_INTERNAL_SERVER_ERROR)


def setup_http_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(Exception, cast("ExceptionHandler", unexpected_error_handler))
