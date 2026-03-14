import asyncio
from uuid import uuid4

from types_aiobotocore_s3.client import S3Client

from match.modules.iam.application.ports.image_gateway import ImageGateway


class S3ImageGateway(ImageGateway):
    def __init__(self, s3_client: S3Client, bucket_name: str) -> None:
        self._s3_client = s3_client
        self._bucket_name = bucket_name

    async def upload_image(self, image: bytes, ext: str) -> str:
        key = f"{uuid4()}.{ext}"
        await self._s3_client.put_object(Bucket=self._bucket_name, Key=key, Body=image)
        return key

    async def get_presigned_url(self, image_key: str) -> str:
        return await self._s3_client.generate_presigned_url(
            ClientMethod="get_object",
            Params={"Bucket": self._bucket_name, "Key": image_key},
        )

    async def get_presigned_urls_many(self, image_keys: list[str]) -> dict[str, str]:
        urls = await asyncio.gather(
            *[self.get_presigned_url(image_key) for image_key in image_keys]
        )
        return dict(zip(image_keys, urls, strict=True))
