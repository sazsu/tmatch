from dataclasses import dataclass, field
from uuid import uuid4

from match import DomainEntity, UserID
from match.modules.moderation.domain.complaint_reason import ComplaintReason
from match.shared.moderation.complaint_id import ComplaintID


@dataclass(kw_only=True)
class ComplaintEntity(DomainEntity[ComplaintID]):
    id: ComplaintID = field(default_factory=lambda: ComplaintID(uuid4()))
    filed_by: UserID
    filed_against: UserID
    reason: ComplaintReason
    message: str

    @classmethod
    def create(
        cls,
        filed_by: UserID,
        filed_against: UserID,
        reason: ComplaintReason,
        message: str,
    ) -> "ComplaintEntity":
        return cls(
            filed_by=filed_by,
            filed_against=filed_against,
            reason=reason,
            message=message,
        )
