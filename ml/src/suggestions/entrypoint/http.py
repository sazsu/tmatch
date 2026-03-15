import logging

from asgi_monitor.integrations.fastapi import (
    MetricsConfig,
    TracingConfig,
    setup_metrics,
    setup_tracing,
)
from asgi_monitor.logging import configure_logging
from fastapi import FastAPI
from faststream import FastStream
from faststream.kafka import KafkaBroker
from faststream.security import SASLScram512
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider

from suggestions.entrypoint.config import Config
from suggestions.presentation.http import setup_http_routers
from suggestions.presentation.http.http_exception_handlers import setup_http_error_handlers
from suggestions.presentation.kafka import setup_kafka_routers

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
    return fastapi_app


def get_faststream_app() -> FastStream:
    security = SASLScram512(username=config.kafka.username, password=config.kafka.password)
    broker = KafkaBroker(f"{config.kafka.host}:{config.kafka.port}", security=security)
    setup_kafka_routers(broker=broker)

    return FastStream(broker)


def get_app() -> FastAPI:
    faststream_app = get_faststream_app()
    fastapi_app = get_fastapi_app()

    fastapi_app.add_event_handler("startup", faststream_app.broker.start)  # type: ignore
    fastapi_app.add_event_handler("shutdown", faststream_app.broker.close)  # type: ignore

    return fastapi_app
