from dishka import Provider, Scope, from_context, provide

from suggestions.entrypoint.config import Config, KafkaConfig, QdrantConfig, RedisConfig


class AppConfigProvider(Provider):
    config = from_context(Config, scope=Scope.APP)

    @provide(scope=Scope.APP)
    def qdrant_config(self, config: Config) -> QdrantConfig:
        return config.qdrant

    @provide(scope=Scope.APP)
    def redis_config(self, config: Config) -> RedisConfig:
        return config.redis

    @provide(scope=Scope.APP)
    def kafka_config(self, config: Config) -> KafkaConfig:
        return config.kafka
