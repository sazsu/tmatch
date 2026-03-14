from datetime import datetime, timezone

from sqlalchemy import JSON, UUID, Column, DateTime, MetaData, String, Table


def utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


METADATA = MetaData()

USERS_TABLE = Table(
    "users",
    METADATA,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("oauth_account_id", String, unique=True),
    Column("logo_url", String, nullable=True),
    Column("email", String, nullable=True),
    Column("fullname", String, nullable=True),
    Column("interests", JSON, nullable=False),
    Column("created_at", DateTime(timezone=True), default=utc_now),
    Column("updated_at", DateTime(timezone=True), default=utc_now, onupdate=utc_now),
)

SWIPE_CARD_TABLE = Table(
    "swipe_cards",
    METADATA,
    Column("user_id", UUID(as_uuid=True), primary_key=True),
    Column("logo_url", String, nullable=True),
    Column("fullname", String, nullable=True),
    Column("interests", JSON, nullable=False),
    Column("created_at", DateTime(timezone=True), default=utc_now),
    Column("updated_at", DateTime(timezone=True), default=utc_now, onupdate=utc_now),
)
