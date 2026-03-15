from dataclasses import dataclass

from match import Commiter, IdenityProvder, Publisher, Request, RequestHandler, UserID
from match.modules.moderation.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.moderation.application.ports.user_gateway import UserGateway
from match.modules.moderation.domain.complaint_entity import ComplaintEntity
from match.modules.moderation.domain.complaint_reason import ComplaintReason
from match.modules.moderation.domain.complaint_repository import ComplaintRepository
from match.shared.moderation.complaint_id import ComplaintID


@dataclass(frozen=True, slots=True)
class FileComplaint(Request[ComplaintID]):
    filed_against: UserID
    reason: ComplaintReason
    message: str | None = None


class FileComplaintHandler(RequestHandler[FileComplaint, ComplaintID]):
    def __init__(
        self,
        complaint_repository: ComplaintRepository,
        user_gateway: UserGateway,
        publisher: Publisher,
        commiter: Commiter,
        identity_provider: IdenityProvder,
    ) -> None:
        self._complaint_repository = complaint_repository
        self._user_gateway = user_gateway
        self._commiter = commiter
        self._publisher = publisher
        self._identity_provider = identity_provider

    async def handle(self, request: FileComplaint) -> ComplaintID:
        if request.reason == ComplaintReason.OTHER and request.message is None:
            message = "Message is required when reason is 'other'"
            raise ApplicationError(message=message, error_type=ErrorType.VALIDATION_ERROR)

        current_user_id = self._identity_provider.get_current_user_id()

        filed_against_user = await self._user_gateway.find_by_id(request.filed_against)
        if filed_against_user is None:
            message = f"User with id: '{request.filed_against}' not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        complaint = ComplaintEntity.create(
            filed_by=current_user_id,
            filed_against=filed_against_user.id,
            reason=request.reason,
            message=request.message,
        )
        await self._complaint_repository.add(complaint=complaint)

        for complaint_notification in complaint.raise_notifications():
            await self._publisher.publish(complaint_notification)

        await self._commiter.commit()
        return complaint.id
