from alembic.config import Config as AlembicConfig
from authlib.integrations.starlette_client import OAuth
from dishka import Provider, Scope, from_context, provide

from match.entrypoint.config import Config


class HttpAppConfigProvider(Provider):
    config = from_context(Config, scope=Scope.APP)

    @provide(scope=Scope.APP, provides=OAuth)
    def oauth(self, config: Config) -> OAuth:
        return config.oauth


class CliAppConfigProvider(Provider):
    config = from_context(Config, scope=Scope.APP)
    alembic_config = from_context(AlembicConfig, scope=Scope.APP)
