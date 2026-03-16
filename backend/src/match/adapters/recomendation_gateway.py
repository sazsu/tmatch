from uuid import UUID

from httpx import AsyncClient
from starlette.status import HTTP_200_OK

from match import UserID
from match.modules.matching.application.ports.recomendation_gateway import RecomendationGateway


class MlRecomendationGateway(RecomendationGateway):
    def __init__(self, client: AsyncClient, base_url: str) -> None:
        self._client = client
        self._base_url = base_url

    async def find_recomendations(self, user_id: UserID, limit: int) -> list[UserID]:
        response = await self._client.get(
            f"{self._base_url}/v1/suggestions/{user_id}",
            params={"limit": limit},
        )
        if response.status_code != HTTP_200_OK:
            return []

        return [UserID(UUID(uid)) for uid in response.json()["result"]]
