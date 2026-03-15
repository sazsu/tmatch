from dataclasses import dataclass, field
from uuid import uuid4

from match import DomainEntity, UserGender, UserID
from match.modules.iam.domain.user_events import (
    UserAgeChanged,
    UserCityChanged,
    UserFullnameChanged,
    UserGenderChanged,
    UserInterestsChanged,
    UserLogoUrlChanged,
)


@dataclass(kw_only=True)
class UserEntity(DomainEntity[UserID]):
    id: UserID = field(default_factory=lambda: UserID(uuid4()))
    oauth_account_id: str
    gender: UserGender | None = field(default=None)
    logo_url: str | None = field(default=None)
    email: str | None = field(default=None)
    age: int | None = field(default=None)
    fullname: str | None = field(default=None)
    interests: list[str] = field(default_factory=list)
    city: str | None = field(default=None)

    def change_fullname(self, fullname: str | None) -> None:
        self.fullname = fullname
        notification = UserFullnameChanged(id=self.id, fullname=fullname)
        self.add_notification(event=notification)

    def change_interests(self, interests: list[str]) -> None:
        self.interests = interests
        notification = UserInterestsChanged(id=self.id, interests=interests)
        self.add_notification(event=notification)

    def change_logo_url(self, logo_url: str | None) -> None:
        self.logo_url = logo_url
        notification = UserLogoUrlChanged(id=self.id, logo_url=logo_url)
        self.add_notification(event=notification)

    def change_age(self, age: int | None) -> None:
        self.age = age
        notification = UserAgeChanged(id=self.id, age=age)
        self.add_notification(event=notification)

    def change_city(self, city: str | None) -> None:
        self.city = city
        notification = UserCityChanged(id=self.id, city=city)
        self.add_notification(notification)

    def change_gender(self, gender: UserGender | None) -> None:
        self.gender = gender
        notification = UserGenderChanged(id=self.id, gender=gender)
        self.add_notification(notification)
