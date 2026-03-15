from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from match.modules.transactions.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.transactions.domain.transaction_entity import TransactionEntity
from match.modules.transactions.domain.transaction_repository import (
    TransactionRepository,
)


class SqlTransactionRepository(TransactionRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_many(self, transactions: list[TransactionEntity]) -> None:
        try:
            self._session.add_all(transactions)
            await self._session.flush()
        except IntegrityError as e:
            message = "Some of the transactions already exist"
            raise ApplicationError(message=message, error_type=ErrorType.ALREADY_EXISTS) from e
