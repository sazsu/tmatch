from abc import ABC, abstractmethod

from match import UserID, UserRole


class TokenContext(ABC):
    @abstractmethod
    def create_access_token(self, id: UserID, role: UserRole) -> str: ...
    @abstractmethod
    def decode_access_token(self, token: str) -> tuple[UserID, UserRole]: ...
    @abstractmethod
    def create_refresh_token(self, id: UserID) -> str: ...
    @abstractmethod
    def decode_refresh_token(self, token: str) -> UserID: ...
