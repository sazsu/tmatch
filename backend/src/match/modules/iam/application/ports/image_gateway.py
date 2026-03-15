from abc import ABC, abstractmethod


class ImageGateway(ABC):
    @abstractmethod
    async def upload_image(self, image: bytes, ext: str) -> str: ...
    @abstractmethod
    async def get_presigned_url(self, image_key: str) -> str: ...
