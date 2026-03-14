from abc import ABC, abstractmethod

from match.shared.iam.user_id import UserID


class IdenityProvder(ABC):
    @abstractmethod
    def require_authentication(self) -> None: ...
    @abstractmethod
    def get_current_user_id(self) -> UserID: ...
