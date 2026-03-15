from dataclasses import asdict
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from starlette.types import ExceptionHandler

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.status import HTTP_500_INTERNAL_SERVER_ERROR

from match.modules.iam.application.common.application_error import ApplicationError as IamError
from match.modules.matching.application.common.application_error import (
    ApplicationError as MatchingError,
)
from match.modules.messaging.application.common.application_error import (
    ApplicationError as MessagingError,
)
from match.modules.moderation.application.common.application_error import (
    ApplicationError as ModerationError,
)
from match.modules.transactions.application.common.application_error import (
    ApplicationError as TransactionsError,
)
from match.presentation.http.http_responses import ErrorData, ErrorResponse
from match.presentation.http.iam.http_exception_handler import iam_error_handler
from match.presentation.http.matching.http_exception_handler import matching_error_handler
from match.presentation.http.messaging.http_exception_handler import messaging_error_handler
from match.presentation.http.moderation.http_exception_handler import (
    moderation_exception_handler,
)
from match.presentation.http.transactions.http_exception_handler import (
    transactions_error_handler,
)


async def unexpected_error_handler(request: Request, exc: Exception) -> JSONResponse:
    error: ErrorResponse = ErrorResponse(
        status=HTTP_500_INTERNAL_SERVER_ERROR,
        error=ErrorData(title="Unexpected error occured", data=None),
        path=request.url.path,
    )
    return JSONResponse(content=asdict(error), status_code=HTTP_500_INTERNAL_SERVER_ERROR)


def setup_http_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(IamError, cast("ExceptionHandler", iam_error_handler))
    app.add_exception_handler(
        MessagingError, cast("ExceptionHandler", messaging_error_handler)
    )
    app.add_exception_handler(MatchingError, cast("ExceptionHandler", matching_error_handler))
    app.add_exception_handler(
        ModerationError, cast("ExceptionHandler", moderation_exception_handler)
    )
    app.add_exception_handler(
        TransactionsError, cast("ExceptionHandler", transactions_error_handler)
    )
    app.add_exception_handler(Exception, cast("ExceptionHandler", unexpected_error_handler))
