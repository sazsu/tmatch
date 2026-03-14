from dataclasses import dataclass

from match import Notification, UserID


@dataclass(slots=True, frozen=True)
class UserCreated(Notification):
    id: UserID
    email: str | None
    fullname: str | None
    logo_url: str | None
    interests: list[str]
    oauth_account_id: str


@dataclass(slots=True, frozen=True)
class UserFullnameChanged(Notification):
    id: UserID
    fullname: str | None


@dataclass(slots=True, frozen=True)
class UserInterestsChanged(Notification):
    id: UserID
    interests: list[str]


@dataclass(slots=True, frozen=True)
class UserLogoUrlChanged(Notification):
    id: UserID
    logo_url: str | None


@dataclass(slots=True, frozen=True)
class UserDeleted(Notification):
    id: UserID
