from dataclasses import dataclass

from match import Commiter, IdenityProvder, Publisher, Request, RequestHandler
from match.modules.iam.application.common.application_error import ApplicationError, ErrorType
from match.modules.iam.application.common.compress_image import _compress
from match.modules.iam.application.ports.image_gateway import ImageGateway
from match.modules.iam.domain.user_repository import UserRepository

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}


@dataclass(slots=True, frozen=True)
class UpdateLogo(Request[None]):
    logo: bytes
    ext: str


class UpdateLogoHandler(RequestHandler[UpdateLogo, None]):
    def __init__(
        self,
        commiter: Commiter,
        publisher: Publisher,
        image_gateway: ImageGateway,
        user_repository: UserRepository,
        identity_provider: IdenityProvder,
    ) -> None:
        self._commiter = commiter
        self._publisher = publisher
        self._image_gateway = image_gateway
        self._user_repository = user_repository
        self._identity_provider = identity_provider

    async def handle(self, request: UpdateLogo) -> None:
        if request.ext.lower() not in ALLOWED_EXTENSIONS:
            message = f"Extension '{request.ext}' not allowed"
            raise ApplicationError(message=message, error_type=ErrorType.VALIDATION_ERROR)

        current_user_id = self._identity_provider.get_current_user_id()
        user = await self._user_repository.find_by_id(id=current_user_id)
        if user is None:
            message = f"User with id: '{current_user_id}' not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        compressed_bytes, ext = _compress(request.logo)
        logo_url = await self._image_gateway.upload_image(image=compressed_bytes, ext=ext)
        user.change_logo_url(logo_url=logo_url)

        for user_notification in user.raise_notifications():
            await self._publisher.publish(notification=user_notification)

        await self._commiter.commit()
