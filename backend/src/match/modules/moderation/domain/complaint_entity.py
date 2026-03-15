from dataclasses import dataclass, field
from uuid import uuid4

from match import DomainEntity, UserID
from match.modules.moderation.domain.complaint_events import ComplaintCreated
from match.modules.moderation.domain.complaint_id import ComplaintID
from match.modules.moderation.domain.complaint_reason import ComplaintReason


@dataclass(kw_only=True)
class ComplaintEntity(DomainEntity[ComplaintID]):
    id: ComplaintID = field(default_factory=lambda: ComplaintID(uuid4()))
    filed_by: UserID
    filed_against: UserID
    reason: ComplaintReason
    message: str | None = field(default=None)

    @classmethod
    def create(
        cls,
        filed_by: UserID,
        filed_against: UserID,
        reason: ComplaintReason,
        message: str | None = None,
    ) -> "ComplaintEntity":
        complaint = cls(
            filed_by=filed_by,
            filed_against=filed_against,
            reason=reason,
            message=message,
        )
        notification = ComplaintCreated(
            id=complaint.id,
            filed_by=complaint.filed_by,
            filed_against=complaint.filed_against,
            reason=complaint.reason,
            message=complaint.message,
        )
        complaint.add_notification(notification)
        return complaint
