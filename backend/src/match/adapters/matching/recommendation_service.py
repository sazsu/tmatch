from match import UserID
from match.modules.matching.application.ports.recommendation_service import (
    RecommendationService,
)


class FakeRecommendationService(RecommendationService):
    async def get_recommended_user_ids(self, for_user_id: UserID, limit: int) -> list[UserID]:
        return [for_user_id for _ in range(limit)]
