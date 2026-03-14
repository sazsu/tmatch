from dataclasses import asdict
from typing import Final

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.status import (
    HTTP_401_UNAUTHORIZED,
    HTTP_403_FORBIDDEN,
    HTTP_404_NOT_FOUND,
    HTTP_409_CONFLICT,
    HTTP_422_UNPROCESSABLE_CONTENT,
    HTTP_500_INTERNAL_SERVER_ERROR,
)

from match.modules.messaging.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.presentation.http.http_responses import ErrorData, ErrorResponse

ERROR_MAP: Final[dict[ErrorType, int]] = {
    ErrorType.APPLICATION_ERROR: HTTP_500_INTERNAL_SERVER_ERROR,
    ErrorType.NOT_FOUND: HTTP_404_NOT_FOUND,
    ErrorType.UNAUTHORIZED: HTTP_403_FORBIDDEN,
    ErrorType.UNAUTHENTICATED: HTTP_401_UNAUTHORIZED,
    ErrorType.ALREADY_EXISTS: HTTP_409_CONFLICT,
    ErrorType.VALIDATION_ERROR: HTTP_422_UNPROCESSABLE_CONTENT,
}


async def messaging_error_handler(request: Request, exc: ApplicationError) -> JSONResponse:
    status = ERROR_MAP.get(exc.error_type, HTTP_500_INTERNAL_SERVER_ERROR)
    error: ErrorResponse = ErrorResponse(
        status=status, error=ErrorData(title=exc.message), path=request.url.path
    )
    return JSONResponse(content=asdict(error), status_code=status)
