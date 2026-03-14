import logging

from asgi_monitor.integrations.fastapi import (
    MetricsConfig,
    TracingConfig,
    setup_metrics,
    setup_tracing,
)
from asgi_monitor.logging import configure_logging
from dishka.integrations.fastapi import setup_dishka as setup_dishka_fastapi
from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from starlette.middleware.sessions import SessionMiddleware

from match.adapters.persistence.sql_mappings import map_domain_entities
from match.entrypoint.config import Config
from match.entrypoint.ioc.build_http_container import build_fastapi_container
from match.presentation.http import setup_http_routers
from match.presentation.http.http_exception_handlers import setup_http_error_handlers

config = Config()
container = build_fastapi_container(config=config)


def get_fastapi_app() -> FastAPI:
    configure_logging(level=logging.INFO, json_format=True, include_trace=True)
    resource = Resource.create(attributes={"service.name": "app"})
    tracer_provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(tracer_provider=tracer_provider)

    fastapi_app = FastAPI()
    fastapi_app.add_middleware(SessionMiddleware, secret_key=config.session.secret_key)

    map_domain_entities()
    setup_http_routers(app=fastapi_app)
    setup_http_error_handlers(app=fastapi_app)
    setup_tracing(
        app=fastapi_app,
        config=TracingConfig(tracer_provider=tracer_provider),
    )
    setup_metrics(
        app=fastapi_app,
        config=MetricsConfig(app_name="app", include_trace_exemplar=True),
    )
    setup_dishka_fastapi(app=fastapi_app, container=container)
    return fastapi_app
