from dataclasses import dataclass, field
from uuid import uuid4

from match import DomainEntity, UserGender, UserID
from match.modules.iam.domain.user_events import (
    UserAgeChanged,
    UserCityChanged,
    UserCreated,
    UserFullnameChanged,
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

    @staticmethod
    def create_user(
        oauth_account_id: str,
        age: int | None = None,
        gender: UserGender | None = None,
        logo_url: str | None = None,
        email: str | None = None,
        fullname: str | None = None,
        interests: list[str] | None = None,
        city: str | None = None,
    ) -> "UserEntity":
        user = UserEntity(
            email=email,
            age=age,
            gender=gender,
            fullname=fullname,
            logo_url=logo_url,
            interests=interests or [],
            oauth_account_id=oauth_account_id,
            city=city,
        )
        notification = UserCreated(
            id=user.id,
            email=email,
            age=age,
            gender=gender,
            logo_url=logo_url,
            fullname=fullname,
            interests=interests or [],
            oauth_account_id=oauth_account_id,
            city=city,
        )
        user.add_notification(event=notification)
        return user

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
