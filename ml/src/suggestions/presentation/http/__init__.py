from fastapi import FastAPI

from suggestions.presentation.http.http_healthcheck_router import HEALTHCHECK_ROUTER


def setup_http_routers(app: FastAPI) -> None:
    app.include_router(HEALTHCHECK_ROUTER)
