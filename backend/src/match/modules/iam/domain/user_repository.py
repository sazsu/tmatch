from abc import ABC, abstractmethod

from match import UserID
from match.modules.iam.domain.user_entity import UserEntity


class UserRepository(ABC):
    @abstractmethod
    async def add(self, user: UserEntity) -> None: ...
    @abstractmethod
    async def find_by_id(self, id: UserID) -> UserEntity | None: ...
    @abstractmethod
    async def find_by_username(self, username: str) -> UserEntity | None: ...
    @abstractmethod
    async def find_by_account_id(self, account_id: str) -> UserEntity | None: ...
