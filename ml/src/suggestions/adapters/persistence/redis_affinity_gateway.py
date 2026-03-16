import json
import math
from uuid import UUID

from redis.asyncio import Redis

from suggestions.application.common.interaction_type import InteractionType
from suggestions.application.ports.affinity_gateway import AffinityGateway
from suggestions.shared.user_id import UserID

_COEFFICIENTS: dict[InteractionType, tuple[float, float]] = {
    InteractionType.LIKE: (0.1, 1.0),
    InteractionType.DISLIKE: (0.03, -1.0),
}


class RedisAffinityGateway(AffinityGateway):
    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    async def record_interaction(
        self,
        user_id: UserID,
        candidate_id: UserID,
        candidate_vector: list[float],
        action: InteractionType,
    ) -> None:
        alpha, sign = _COEFFICIENTS[action]
        raw = await self._redis.get(f"ema:{user_id}")
        current = json.loads(raw) if raw else [0.0] * len(candidate_vector)

        updated = [
            (1 - alpha) * c + alpha * sign * v
            for c, v in zip(current, candidate_vector, strict=True)
        ]
        norm = math.sqrt(sum(v * v for v in updated))
        normalized = [v / norm for v in updated] if norm > 0 else updated

        await self._redis.set(f"ema:{user_id}", json.dumps(normalized))
        await self._redis.sadd(f"interacted:{user_id}", str(candidate_id))

    async def get_preference_vector(self, user_id: UserID) -> list[float] | None:
        raw = await self._redis.get(f"ema:{user_id}")
        return json.loads(raw) if raw else None

    async def get_interacted_ids(self, user_id: UserID) -> set[UserID]:
        ids = await self._redis.smembers(f"interacted:{user_id}")
        return {UserID(UUID(uid.decode())) for uid in ids}

    async def mark_interacted(self, user_id: UserID, candidate_id: UserID) -> None:
        await self._redis.sadd(f"interacted:{user_id}", str(candidate_id))
