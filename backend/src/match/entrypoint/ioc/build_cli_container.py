from alembic.config import Config as AlembicConfig
from dishka import Container, make_container

from match.entrypoint.config import Config
from match.entrypoint.ioc.providers.config_provider import CliAppConfigProvider


def build_cli_container(config: Config, alembic: AlembicConfig) -> Container:
    container = make_container(
        CliAppConfigProvider(),
        context={Config: config, AlembicConfig: alembic},
    )
    return container
