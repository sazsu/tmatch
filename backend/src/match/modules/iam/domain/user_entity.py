from dataclasses import dataclass, field
from uuid import uuid4

from match import DomainEntity, UserID
from match.modules.iam.domain.user_events import (
    UserCreated,
    UserFullnameChanged,
    UserInterestsChanged,
    UserLogoUrlChanged,
)


@dataclass(kw_only=True)
class UserEntity(DomainEntity[UserID]):
    id: UserID = field(default_factory=lambda: UserID(uuid4()))
    oauth_account_id: str
    logo_url: str | None = field(default=None)
    email: str | None = field(default=None)
    fullname: str | None = field(default=None)
    interests: list[str] = field(default_factory=list)

    @staticmethod
    def create_user(
        oauth_account_id: str,
        logo_url: str | None = None,
        email: str | None = None,
        fullname: str | None = None,
        interests: list[str] | None = None,
    ) -> "UserEntity":
        user = UserEntity(
            email=email,
            fullname=fullname,
            logo_url=logo_url,
            interests=interests or [],
            oauth_account_id=oauth_account_id,
        )
        notification = UserCreated(
            id=user.id,
            email=email,
            logo_url=logo_url,
            fullname=fullname,
            interests=interests or [],
            oauth_account_id=oauth_account_id,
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
