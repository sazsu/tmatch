from dishka import AsyncContainer, make_async_container
from dishka.integrations.faststream import FastStreamProvider

from suggestions.entrypoint.config import Config
from suggestions.entrypoint.ioc.providers.config_provider import AppConfigProvider
from suggestions.entrypoint.ioc.providers.handlers_provider import AppHandlersProvider
from suggestions.entrypoint.ioc.providers.infrastructure_provider import (
    AppInfrastructureProvider,
)


def build_faststream_container(config: Config) -> AsyncContainer:
    return make_async_container(
        FastStreamProvider(),
        AppConfigProvider(),
        AppInfrastructureProvider(),
        AppHandlersProvider(),
        context={Config: config},
    )
