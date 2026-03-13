from datetime import datetime, timezone

from sqlalchemy import UUID, Column, DateTime, Enum, MetaData, String, Table

from match import UserRole


def utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


METADATA = MetaData()

USERS_TABLE = Table(
    "users",
    METADATA,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("username", String, nullable=False, unique=True),
    Column("password", String, nullable=False),
    Column("role", Enum(UserRole), nullable=False),
    Column("created_at", DateTime(timezone=True), default=utc_now),
    Column("updated_at", DateTime(timezone=True), default=utc_now, onupdate=utc_now),
)
