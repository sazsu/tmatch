from match import UserGender, UserID
from match.modules.matching.domain.swipe_card_entity import SwipeCardEntity
from match.modules.matching.domain.swipe_card_events import SwipeCardCreated


def create_swipe_card(
    user_id: UserID,
    gender: UserGender | None = None,
    age: int | None = None,
    logo_url: str | None = None,
    fullname: str | None = None,
    interests: list[str] | None = None,
    city: str | None = None,
) -> SwipeCardEntity:
    swipe_card = SwipeCardEntity(
        age=age,
        gender=gender,
        user_id=user_id,
        logo_url=logo_url,
        fullname=fullname,
        interests=interests or [],
        city=city,
    )
    event = SwipeCardCreated(
        id=swipe_card.id,
        age=age,
        gender=gender,
        user_id=user_id,
        logo_url=logo_url,
        fullname=fullname,
        interests=interests or [],
        city=city,
    )
    swipe_card.add_notification(event=event)
    return swipe_card
