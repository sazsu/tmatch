from dataclasses import dataclass

from match import Notification, UserID
from match.modules.moderation.domain.complaint_id import ComplaintID
from match.modules.moderation.domain.complaint_reason import ComplaintReason


@dataclass(frozen=True, slots=True)
class ComplaintCreated(Notification):
    id: ComplaintID
    filed_by: UserID
    filed_against: UserID
    reason: ComplaintReason
    message: str | None
