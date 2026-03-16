from abc import ABC, abstractmethod

from suggestions.shared.user_id import UserID


class SimilarityGateway(ABC):
    @abstractmethod
    async def find_similar(
        self, query_vector: list[float], limit: int, exclude_ids: set[UserID]
    ) -> list[tuple[UserID, float]]: ...

    @abstractmethod
    async def get_vector(self, user_id: UserID) -> list[float] | None: ...

    @abstractmethod
    async def upsert(self, user_id: UserID, interests: list[str]) -> None: ...

    @abstractmethod
    async def delete(self, user_id: UserID) -> None: ...
