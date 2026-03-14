from sqlalchemy.orm import registry

from match.adapters.persistence.sql_tables import (
    CHATS_TABLE,
    MATCHES_TABLE,
    COMPLAINTS_TABLE,
    MATCHES_TABLE,
    MESSAGES_TABLE,
    METADATA,
    SWIPE_CARD_TABLE,
    SWIPES_TABLE,
    USERS_TABLE,
)
from match.modules.iam.domain.user_entity import UserEntity
from match.modules.matching.domain.match_entity import MatchEntity
from match.modules.matching.domain.swipe_card_entity import SwipeCardEntity
from match.modules.matching.domain.swipe_entity import SwipeEntity
from match.modules.messaging.domain.chat_entity import ChatEntity
from match.modules.messaging.domain.message_entity import MessageEntity
from match.modules.moderation.domain.complaint_entity import ComplaintEntity

REGISTRY = registry(metadata=METADATA)


def map_domain_entities() -> None:
    REGISTRY.map_imperatively(
        UserEntity,
        USERS_TABLE,
        properties={
            "id": USERS_TABLE.c.id,
            "age": USERS_TABLE.c.age,
            "gender": USERS_TABLE.c.gender,
            "email": USERS_TABLE.c.email,
            "fullname": USERS_TABLE.c.fullname,
            "logo_url": USERS_TABLE.c.logo_url,
            "interests": USERS_TABLE.c.interests,
            "oauth_account_id": USERS_TABLE.c.oauth_account_id,
            "city": USERS_TABLE.c.city,
        },
    )
    REGISTRY.map_imperatively(
        ChatEntity,
        CHATS_TABLE,
        properties={
            "id": CHATS_TABLE.c.id,
            "chat_owner": CHATS_TABLE.c.chat_owner,
            "chat_member": CHATS_TABLE.c.chat_member,
        },
    )
    REGISTRY.map_imperatively(
        MessageEntity,
        MESSAGES_TABLE,
        properties={
            "id": MESSAGES_TABLE.c.id,
            "chat_id": MESSAGES_TABLE.c.chat_id,
            "owner_id": MESSAGES_TABLE.c.owner_id,
            "content": MESSAGES_TABLE.c.content,
        },
    )
    REGISTRY.map_imperatively(
        SwipeCardEntity,
        SWIPE_CARD_TABLE,
        properties={
            "id": SWIPE_CARD_TABLE.c.user_id,
            "gender": SWIPE_CARD_TABLE.c.gender,
            "age": SWIPE_CARD_TABLE.c.age,
            "user_id": SWIPE_CARD_TABLE.c.user_id,
            "logo_url": SWIPE_CARD_TABLE.c.logo_url,
            "fullname": SWIPE_CARD_TABLE.c.fullname,
            "interests": SWIPE_CARD_TABLE.c.interests,
            "city": SWIPE_CARD_TABLE.c.city,
        },
    )
    REGISTRY.map_imperatively(
        SwipeEntity,
        SWIPES_TABLE,
        properties={
            "id": SWIPES_TABLE.c.id,
            "swiper_id": SWIPES_TABLE.c.swiper_id,
            "card_id": SWIPES_TABLE.c.card_id,
            "direction": SWIPES_TABLE.c.direction,
        },
    )
    REGISTRY.map_imperatively(
        MatchEntity,
        MATCHES_TABLE,
        properties={
            "id": MATCHES_TABLE.c.id,
            "card_id": MATCHES_TABLE.c.card_id,
            "matched_card_id": MATCHES_TABLE.c.matched_card_id,
        },
    )
    REGISTRY.map_imperatively(
        ComplaintEntity,
        COMPLAINTS_TABLE,
        properties={
            "id": COMPLAINTS_TABLE.c.id,
            "filed_by": COMPLAINTS_TABLE.c.filed_by,
            "filed_against": COMPLAINTS_TABLE.c.filed_against,
            "reason": COMPLAINTS_TABLE.c.reason,
            "message": COMPLAINTS_TABLE.c.message,
        }
    )
    REGISTRY.map_imperatively(
        SwipeEntity,
        SWIPES_TABLE,
        properties={
            "id": SWIPES_TABLE.c.id,
            "swiper_id": SWIPES_TABLE.c.swiper_id,
            "card_id": SWIPES_TABLE.c.card_id,
            "direction": SWIPES_TABLE.c.direction,
        },
    )
    REGISTRY.map_imperatively(
        MatchEntity,
        MATCHES_TABLE,
        properties={
            "id": MATCHES_TABLE.c.id,
            "card_id": MATCHES_TABLE.c.card_id,
            "matched_card_id": MATCHES_TABLE.c.matched_card_id,
        },
    )
    REGISTRY.map_imperatively(
        ComplaintEntity,
        COMPLAINTS_TABLE,
        properties={
            "id": COMPLAINTS_TABLE.c.user_id,
            "filed_by": COMPLAINTS_TABLE.c.filed_by,
            "filed_against": COMPLAINTS_TABLE.c.filed_against,
            "reason": COMPLAINTS_TABLE.c.reason,
            "message": COMPLAINTS_TABLE.c.message,
        },
    )
