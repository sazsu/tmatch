from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    UUID,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    UniqueConstraint,
)

from match import UserGender


def utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


METADATA = MetaData()

USERS_TABLE = Table(
    "users",
    METADATA,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("oauth_account_id", String, unique=True),
    Column("logo_url", String, nullable=True),
    Column("age", Integer, nullable=True),
    Column("gender", Enum(UserGender), nullable=True),
    Column("email", String, nullable=True),
    Column("fullname", String, nullable=True),
    Column("interests", JSON, nullable=False),
    Column("city", String, nullable=True),
    Column("created_at", DateTime(timezone=True), default=utc_now),
    Column("updated_at", DateTime(timezone=True), default=utc_now, onupdate=utc_now),
)

CHATS_TABLE = Table(
    "chats",
    METADATA,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("chat_owner", UUID(as_uuid=True), ForeignKey("users.id")),
    Column("chat_member", UUID(as_uuid=True), ForeignKey("users.id")),
    Column("created_at", DateTime(timezone=True), default=utc_now),
    UniqueConstraint("chat_owner", "chat_member", name="unique_chat"),
)

MESSAGES_TABLE = Table(
    "messages",
    METADATA,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("chat_id", UUID(as_uuid=True), ForeignKey("chats.id")),
    Column("owner_id", UUID(as_uuid=True), ForeignKey("users.id")),
    Column("content", String),
    Column("created_at", DateTime(timezone=True), default=utc_now),
)

SWIPE_CARD_TABLE = Table(
    "swipe_cards",
    METADATA,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("user_id", UUID(as_uuid=True)),
    Column("age", Integer, nullable=True),
    Column("gender", Enum(UserGender), nullable=True),
    Column("logo_url", String, nullable=True),
    Column("fullname", String, nullable=True),
    Column("interests", JSON, nullable=False),
    Column("city", String, nullable=True),
    Column("created_at", DateTime(timezone=True), default=utc_now),
    Column("updated_at", DateTime(timezone=True), default=utc_now, onupdate=utc_now),
)
