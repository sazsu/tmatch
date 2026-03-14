from sqlalchemy.orm import registry

from match.adapters.persistence.sql_tables import METADATA, USERS_TABLE
from match.modules.iam.domain.user_entity import UserEntity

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
