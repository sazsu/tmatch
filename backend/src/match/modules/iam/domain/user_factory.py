from match import UserGender
from match.modules.iam.domain.user_entity import UserEntity
from match.modules.iam.domain.user_events import UserCreated


def create_user(
    oauth_account_id: str,
    age: int | None = None,
    gender: UserGender | None = None,
    logo_url: str | None = None,
    email: str | None = None,
    fullname: str | None = None,
    interests: list[str] | None = None,
    city: str | None = None,
) -> UserEntity:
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
