from dishka import Container, make_container

from suggestions.entrypoint.config import Config
from suggestions.entrypoint.ioc.providers.config_provider import AppConfigProvider
from suggestions.entrypoint.ioc.providers.infrastructure_provider import (
    CliInfrastructureProvider,
)


def build_cli_container(config: Config) -> Container:
    return make_container(
        AppConfigProvider(),
        CliInfrastructureProvider(),
        context={Config: config},
    )
