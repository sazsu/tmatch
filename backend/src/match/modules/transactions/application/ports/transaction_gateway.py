from abc import ABC, abstractmethod

from match import UserID
from match.modules.transactions.application.models.pagination import Pagination
from match.modules.transactions.application.models.transaction import Transaction


class TransactionGateway(ABC):
    @abstractmethod
    async def get_by_user_id(
        self, user_id: UserID, pagination: Pagination
    ) -> list[Transaction]: ...
