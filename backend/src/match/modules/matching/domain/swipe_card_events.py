from dataclasses import dataclass

from match import Notification, UserGender, UserID
from match.modules.matching.domain.swipe_card_id import SwipeCardID


@dataclass(slots=True, frozen=True)
class SwipeCardCreated(Notification):
    id: SwipeCardID
    user_id: UserID
    gender: UserGender | None
    age: int | None
    logo_url: str | None
    fullname: str | None
    interests: list[str]
    city: str | None


@dataclass(slots=True, frozen=True)
class SwipeCardFullnameChanged(Notification):
    id: SwipeCardID
    fullname: str | None


@dataclass(slots=True, frozen=True)
class SwipeCardInterestsChanged(Notification):
    id: SwipeCardID
    interests: list[str]


@dataclass(slots=True, frozen=True)
class SwipeCardLogoUrlChanged(Notification):
    id: SwipeCardID
    logo_url: str | None


@dataclass(slots=True, frozen=True)
class SwipeCardAgeChanged(Notification):
    id: SwipeCardID
    age: int | None


@dataclass(slots=True, frozen=True)
class SwipeCardCityChanged(Notification):
    id: SwipeCardID
    city: str | None


@dataclass(slots=True, frozen=True)
class SwipeCardGenderChanged(Notification):
    id: SwipeCardID
    gender: UserGender | None
