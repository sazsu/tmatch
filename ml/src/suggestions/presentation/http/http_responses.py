from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Generic, TypeVar
from uuid import uuid4

TResult = TypeVar("TResult")
TError = TypeVar("TError")
TItem = TypeVar("TItem")


@dataclass(slots=True, frozen=True)
class PaginatedResult(Generic[TItem]):
    items: list[TItem]
    total: int = field(default=0)


@dataclass(slots=True, frozen=True)
class OkResponse(Generic[TResult]):
    status: int = field(default=200)
    result: TResult | None = field(default=None)


@dataclass(slots=True, frozen=True)
class ErrorData(Generic[TError]):
    title: str = field(default="Unknown error occurred")
    data: TError | None = field(default=None)


@dataclass(slots=True, frozen=True)
class ErrorResponse(Generic[TError]):
    status: int = field(default=500)
    error: ErrorData[TError] = field(default_factory=ErrorData)
    path: str = field(default="/")
    trace_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: str = field(default=datetime.now(tz=timezone.utc).isoformat())
