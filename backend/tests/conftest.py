from collections.abc import AsyncIterable
from os import environ

from httpx import AsyncClient


async def http_client() -> AsyncIterable[AsyncClient]:
    async with AsyncClient(base_url=environ["API_URL"]) as client:
        yield client
