from abc import ABC, abstractmethod

from match import UserID
from match.modules.iam.application.models.filters import UserFilters
from match.modules.iam.application.models.pagination import Pagination
from match.modules.iam.application.models.user import User


class UserGateway(ABC):
    @abstractmethod
    async def find_all(self, pagination: Pagination, filters: UserFilters) -> list[User]: ...
    @abstractmethod
    async def find_by_id(self, id: UserID) -> User | None: ...
