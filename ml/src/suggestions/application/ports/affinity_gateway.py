from abc import ABC, abstractmethod

from suggestions.application.common.interaction_type import InteractionType
from suggestions.shared.user_id import UserID


class AffinityGateway(ABC):
    @abstractmethod
    async def record_interaction(
        self,
        user_id: UserID,
        candidate_id: UserID,
        candidate_vector: list[float],
        action: InteractionType,
    ) -> None: ...

    @abstractmethod
    async def get_preference_vector(self, user_id: UserID) -> list[float] | None: ...

    @abstractmethod
    async def get_interacted_ids(self, user_id: UserID) -> set[UserID]: ...

    @abstractmethod
    async def mark_interacted(self, user_id: UserID, candidate_id: UserID) -> None: ...
