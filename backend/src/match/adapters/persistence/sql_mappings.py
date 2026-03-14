from sqlalchemy.orm import registry

from match.adapters.persistence.sql_tables import METADATA, SWIPE_CARD_TABLE, USERS_TABLE
from match.modules.iam.domain.user_entity import UserEntity
from match.modules.matching.domain.swipe_card_entity import SwipeCardEntity

REGISTRY = registry(metadata=METADATA)


def map_domain_entities() -> None:
    REGISTRY.map_imperatively(
        UserEntity,
        USERS_TABLE,
        properties={
            "id": USERS_TABLE.c.id,
            "email": USERS_TABLE.c.email,
            "fullname": USERS_TABLE.c.fullname,
            "logo_url": USERS_TABLE.c.logo_url,
            "interests": USERS_TABLE.c.interests,
            "oauth_account_id": USERS_TABLE.c.oauth_account_id,
        },
    )
    REGISTRY.map_imperatively(
        SwipeCardEntity,
        SWIPE_CARD_TABLE,
        properties={
            "user_id": SWIPE_CARD_TABLE.c.user_id,
            "logo_url": SWIPE_CARD_TABLE.c.logo_url,
            "fullname": SWIPE_CARD_TABLE.c.fullname,
            "interests": SWIPE_CARD_TABLE.c.interests,
        },
    )
