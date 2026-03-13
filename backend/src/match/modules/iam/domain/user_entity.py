from dataclasses import dataclass, field
from uuid import uuid4

from match import DomainEntity, UserID, UserRole
from match.modules.iam.domain.user_events import PasswordChanged, RoleChanged, UserCreated


@dataclass(kw_only=True)
class UserEntity(DomainEntity[UserID]):
    id: UserID = field(default_factory=lambda: UserID(uuid4()))
    username: str
    password_hash: str
    role: UserRole = field(default_factory=lambda: UserRole.USER)

    def change_password(self, new_password: str) -> None:
        self.password_hash = new_password
        event = PasswordChanged(id=self.id, new_password=new_password)
        self.add_notification(event=event)

    def change_role(self, new_role: UserRole) -> None:
        self.role = new_role
        event = RoleChanged(id=self.id, new_role=new_role)
        self.add_notification(event=event)

    @staticmethod
    def create(username: str, password_hash: str, role: UserRole) -> "UserEntity":
        user = UserEntity(username=username, password_hash=password_hash, role=role)
        event = UserCreated(id=user.id, username=username, role=role)
        user.add_notification(event=event)
        return user
