from abc import ABC, abstractmethod


class PasswordHasher(ABC):
    @abstractmethod
    def hash_password(self, raw_password: str) -> str: ...
    @abstractmethod
    def check_password(self, raw: str, hashed: str) -> bool: ...
