from dataclasses import dataclass, field
from enum import Enum, auto


class ErrorType(str, Enum):
    APPLICATION_ERROR = auto()
    UNAUTHORIZED = auto()
    UNAUTHENTICATED = auto()
    NOT_FOUND = auto()
    ALREADY_EXISTS = auto()
    VALIDATION_ERROR = auto()


@dataclass(frozen=True, kw_only=True, slots=True)
class ApplicationError(Exception):
    message: str = field(default="An error occurred")
    error_type: ErrorType = field(default=ErrorType.APPLICATION_ERROR)
