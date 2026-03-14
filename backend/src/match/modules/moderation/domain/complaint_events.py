from dataclasses import dataclass

from match import ComplaintID, Notification, UserID


@dataclass(frozen=True, slots=True)
class ComplaintCreated(Notification):
    id: ComplaintID
    filed_by: UserID
    filed_against: UserID
