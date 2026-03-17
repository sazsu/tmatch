from dataclasses import dataclass

from match import IdenityProvder, Request, RequestHandler
from match.modules.transactions.application.models.pagination import Pagination
from match.modules.transactions.application.models.transaction import Transaction
from match.modules.transactions.application.ports.transaction_gateway import TransactionGateway


@dataclass(frozen=True, slots=True)
class GetTransactions(Request[list[Transaction]]):
    pagination: Pagination


class GetTransactionsHandler(RequestHandler[GetTransactions, list[Transaction]]):
    def __init__(
        self,
        transaction_gateway: TransactionGateway,
        identity_provider: IdenityProvder,
    ) -> None:
        self._transaction_gateway = transaction_gateway
        self._identity_provider = identity_provider
        super().__init__()

    async def handle(self, request: GetTransactions) -> list[Transaction]:
        current_user_id = self._identity_provider.get_current_user_id()
        transactions = await self._transaction_gateway.get_by_user_id(
            user_id=current_user_id, pagination=request.pagination
        )
        return transactions
