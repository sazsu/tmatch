from dataclasses import dataclass

from match import Notification, UserID, UserRole


@dataclass(slots=True, frozen=True)
class UserCreated(Notification):
    id: UserID
    username: str
    role: UserRole


@dataclass(slots=True, frozen=True)
class PasswordChanged(Notification):
    id: UserID
    new_password: str


@dataclass(slots=True, frozen=True)
class RoleChanged(Notification):
    id: UserID
    new_role: UserRole


@dataclass(slots=True, frozen=True)
class UserDeleted(Notification):
    id: UserID
