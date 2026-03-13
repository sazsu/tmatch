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
            "username": USERS_TABLE.c.username,
            "password_hash": USERS_TABLE.c.password,
            "role": USERS_TABLE.c.role,
        },
    )
