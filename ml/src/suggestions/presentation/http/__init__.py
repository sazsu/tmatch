from fastapi import FastAPI

from suggestions.presentation.http.http_healthcheck_router import HEALTHCHECK_ROUTER
from suggestions.presentation.http.http_suggestions_router import SUGGESTIONS_ROUTER


def setup_http_routers(app: FastAPI) -> None:
    app.include_router(HEALTHCHECK_ROUTER)
    app.include_router(SUGGESTIONS_ROUTER, prefix="/api/v1")
