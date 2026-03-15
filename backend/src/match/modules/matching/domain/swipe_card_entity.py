from dataclasses import dataclass, field
from uuid import uuid4

from match import DomainEntity, UserGender, UserID
from match.modules.matching.domain.swipe_card_events import (
    SwipeCardAgeChanged,
    SwipeCardCityChanged,
    SwipeCardFullnameChanged,
    SwipeCardGenderChanged,
    SwipeCardInterestsChanged,
    SwipeCardLogoUrlChanged,
)
from match.modules.matching.domain.swipe_card_id import SwipeCardID


@dataclass(kw_only=True)
class SwipeCardEntity(DomainEntity[SwipeCardID]):
    id: SwipeCardID = field(default_factory=lambda: SwipeCardID(uuid4()))
    user_id: UserID
    gender: UserGender | None = field(default=None)
    age: int | None = field(default=None)
    logo_url: str | None = field(default=None)
    fullname: str | None = field(default=None)
    interests: list[str] = field(default_factory=list)
    city: str | None = field(default=None)

    def change_fullname(self, fullname: str | None) -> None:
        self.fullname = fullname
        event = SwipeCardFullnameChanged(id=self.id, fullname=fullname)
        self.add_notification(event=event)

    def change_interests(self, interests: list[str]) -> None:
        self.interests = interests
        event = SwipeCardInterestsChanged(id=self.id, interests=interests)
        self.add_notification(event=event)

    def change_logo_url(self, logo_url: str | None) -> None:
        self.logo_url = logo_url
        event = SwipeCardLogoUrlChanged(id=self.id, logo_url=logo_url)
        self.add_notification(event=event)

    def change_age(self, age: int | None) -> None:
        self.age = age
        event = SwipeCardAgeChanged(id=self.id, age=age)
        self.add_notification(event=event)

    def change_city(self, city: str | None) -> None:
        self.city = city
        event = SwipeCardCityChanged(id=self.id, city=city)
        self.add_notification(event=event)

    def change_gender(self, gender: UserGender | None) -> None:
        self.gender = gender
        event = SwipeCardGenderChanged(id=self.id, gender=gender)
        self.add_notification(event=event)
