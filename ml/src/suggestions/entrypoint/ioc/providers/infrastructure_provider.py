from collections.abc import AsyncIterable, Iterable

from dishka import Provider, Scope, WithParents, provide
from qdrant_client import AsyncQdrantClient, QdrantClient
from redis.asyncio import Redis

from suggestions.adapters.persistence.qdrant_similarity_gateway import QdrantSimilarityGateway
from suggestions.adapters.persistence.redis_affinity_gateway import RedisAffinityGateway
from suggestions.entrypoint.config import QdrantConfig, RedisConfig


class AppInfrastructureProvider(Provider):
    @provide(scope=Scope.APP, provides=AsyncQdrantClient)
    async def qdrant_client(self, config: QdrantConfig) -> AsyncIterable[AsyncQdrantClient]:
        client = AsyncQdrantClient(
            host=config.host, port=int(config.port), api_key=config.api_key, https=False
        )
        yield client
        await client.close()

    @provide(scope=Scope.APP, provides=Redis)
    async def redis_client(self, config: RedisConfig) -> AsyncIterable[Redis]:
        async with Redis(
            host=config.host,
            port=int(config.port),
            password=config.password,
            username=config.username,
        ) as client:
            yield client

    @provide(scope=Scope.APP, provides=WithParents[QdrantSimilarityGateway])
    async def similarity_gateway(
        self, client: AsyncQdrantClient
    ) -> WithParents[QdrantSimilarityGateway]:
        gateway = QdrantSimilarityGateway(client=client)
        return gateway

    @provide(scope=Scope.APP, provides=WithParents[RedisAffinityGateway])
    def affinity_gateway(self, redis: Redis) -> WithParents[RedisAffinityGateway]:
        return RedisAffinityGateway(redis=redis)


class CliInfrastructureProvider(Provider):
    @provide(scope=Scope.APP, provides=QdrantClient)
    def qdrant_client(self, config: QdrantConfig) -> Iterable[QdrantClient]:
        client = QdrantClient(
            host=config.host, port=int(config.port), api_key=config.api_key, https=False
        )
        yield client
        client.close()
