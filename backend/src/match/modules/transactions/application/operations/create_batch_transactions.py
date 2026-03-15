from dataclasses import dataclass
from datetime import datetime

from match import Commiter, IdenityProvder, Publisher, Request, RequestHandler
from match.modules.transactions.domain.transaction_entity import TransactionEntity
from match.modules.transactions.domain.transaction_repository import (
    TransactionRepository,
)


@dataclass(frozen=True, slots=True)
class TransactionRequest:
    party_rk: str
    transaction_rk: str
    real_transaction_datetime: datetime
    merchant_type_code: str
    merchant: str
    category: str


@dataclass(frozen=True, slots=True)
class CreateBatchTransactions(Request[None]):
    transactions: list[TransactionRequest]


class CreateBatchTransactionHandler(RequestHandler[CreateBatchTransactions, None]):
    def __init__(
        self,
        transaction_repository: TransactionRepository,
        publisher: Publisher,
        commiter: Commiter,
        identity_provider: IdenityProvder,
    ) -> None:
        self._transaction_repository = transaction_repository
        self._publisher = publisher
        self._commiter = commiter
        self._identity_provider = identity_provider

    async def handle(self, request: CreateBatchTransactions) -> None:
        current_user_id = self._identity_provider.get_current_user_id()

        transactions: list[TransactionEntity] = []
        for transaction_request in request.transactions:
            transaction = TransactionEntity.create(
                user_id=current_user_id,
                party_rk=transaction_request.party_rk,
                transaction_rk=transaction_request.transaction_rk,
                real_transaction_datetime=transaction_request.real_transaction_datetime,
                merchant_type_code=transaction_request.merchant_type_code,
                merchant=transaction_request.merchant,
                category=transaction_request.category,
            )
            transactions.append(transaction)
        await self._transaction_repository.add_many(transactions)

        for transaction in transactions:
            for notification in transaction.raise_notifications():
                await self._publisher.publish(notification)

        await self._commiter.commit()
