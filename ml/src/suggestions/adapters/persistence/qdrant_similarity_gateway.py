import math
from typing import cast
from uuid import UUID

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import (
    Distance,
    Filter,
    HasIdCondition,
    PointIdsList,
    PointStruct,
    VectorParams,
)

from suggestions.application.ports.similarity_gateway import SimilarityGateway
from suggestions.shared.user_id import UserID

_COLLECTION: str = "user_profiles"
_DIM: int = 256


class QdrantSimilarityGateway(SimilarityGateway):
    def __init__(self, client: AsyncQdrantClient) -> None:
        self._client = client

    @staticmethod
    def _encode(interests: list[str]) -> list[float]:
        vector = [0.0] * _DIM
        for interest in interests:
            vector[hash(interest) % _DIM] += 1.0
        norm = math.sqrt(sum(v * v for v in vector))
        return [v / norm for v in vector] if norm > 0 else vector

    @staticmethod
    def _build_filter(ids: set[UserID]) -> Filter | None:
        if not ids:
            return None
        return Filter(must_not=[HasIdCondition(has_id=[str(uid) for uid in ids])])

    async def find_similar(
        self, query_vector: list[float], limit: int, exclude_ids: set[UserID]
    ) -> list[tuple[UserID, float]]:
        response = await self._client.query_points(
            collection_name=_COLLECTION,
            query=query_vector,
            limit=limit,
            query_filter=self._build_filter(exclude_ids),
        )
        return [(UserID(UUID(str(r.id))), r.score) for r in response.points]

    async def get_vector(self, user_id: UserID) -> list[float] | None:
        points = await self._client.retrieve(
            collection_name=_COLLECTION, ids=[str(user_id)], with_vectors=True
        )
        if not points or not isinstance(points[0].vector, list):
            return None
        return cast("list[float]", points[0].vector)

    async def upsert(self, user_id: UserID, interests: list[str]) -> None:
        await self._client.upsert(
            collection_name=_COLLECTION,
            points=[PointStruct(id=str(user_id), vector=self._encode(interests))],
        )

    async def delete(self, user_id: UserID) -> None:
        await self._client.delete(
            collection_name=_COLLECTION,
            points_selector=PointIdsList(points=[str(user_id)]),
        )

    async def ensure_collection(self) -> None:
        if not await self._client.collection_exists(_COLLECTION):
            await self._client.create_collection(
                collection_name=_COLLECTION,
                vectors_config=VectorParams(size=_DIM, distance=Distance.COSINE),
            )
