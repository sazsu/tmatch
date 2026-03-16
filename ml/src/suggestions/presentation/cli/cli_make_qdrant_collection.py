import click
from dishka import FromDishka
from dishka.integrations.click import inject
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams


@click.command()
@click.option("--collection-name", required=True, help="Collection name")
@inject
def make_qdrant_collection(collection_name: str, client: FromDishka[QdrantClient]) -> None:
    if not client.collection_exists(collection_name=collection_name):
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=256, distance=Distance.COSINE),
        )
