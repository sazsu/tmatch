import logging

from asgi_monitor.integrations.fastapi import (
    MetricsConfig,
    TracingConfig,
    setup_metrics,
    setup_tracing,
)
from asgi_monitor.logging import configure_logging
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider

from suggestions.entrypoint.config import Config
from suggestions.entrypoint.ioc.build_http_container import build_fastapi_container
from suggestions.presentation.http import setup_http_routers
from suggestions.presentation.http.http_exception_handlers import setup_http_error_handlers

config = Config()


def get_fastapi_app() -> FastAPI:
    configure_logging(level=logging.INFO, json_format=True, include_trace=True)
    resource = Resource.create(attributes={"service.name": "app"})
    tracer_provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(tracer_provider=tracer_provider)

    fastapi_app = FastAPI()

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

    container = build_fastapi_container(config)
    setup_dishka(app=fastapi_app, container=container)

    return fastapi_app
