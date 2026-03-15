from abc import ABC, abstractmethod

from match.modules.transactions.domain.transaction_entity import TransactionEntity


class TransactionRepository(ABC):
    @abstractmethod
    async def add_many(self, transactions: list[TransactionEntity]) -> None: ...
