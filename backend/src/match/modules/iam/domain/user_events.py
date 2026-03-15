from dataclasses import dataclass

from match import Notification, UserGender, UserID


@dataclass(slots=True, frozen=True)
class UserCreated(Notification):
    id: UserID
    age: int | None
    email: str | None
    gender: UserGender | None
    fullname: str | None
    logo_url: str | None
    interests: list[str]
    oauth_account_id: str
    city: str | None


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
class UserAgeChanged(Notification):
    id: UserID
    age: int | None


@dataclass(slots=True, frozen=True)
class UserCityChanged(Notification):
    id: UserID
    city: str | None


@dataclass(slots=True, frozen=True)
class UserGenderChanged(Notification):
    id: UserID
    gender: UserGender | None
