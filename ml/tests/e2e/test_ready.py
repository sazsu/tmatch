from httpx import AsyncClient
from starlette.status import HTTP_200_OK


async def test_ready(http_client: AsyncClient) -> None:
    response = await http_client.get("/ready")

    assert response.status_code == HTTP_200_OK
