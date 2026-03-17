from operator import eq
from typing import Any

from sqlalchemy import Row, select
from sqlalchemy.ext.asyncio import AsyncSession

from match import UserID
from match.adapters.persistence.sql_tables import TRANSACTIONS_TABLE
from match.modules.transactions.application.models.pagination import Pagination
from match.modules.transactions.application.models.transaction import Transaction
from match.modules.transactions.application.ports.transaction_gateway import TransactionGateway


class SqlTransactionGateway(TransactionGateway):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_user_id(
        self, user_id: UserID, pagination: Pagination
    ) -> list[Transaction]:
        stmt = (
            select(TRANSACTIONS_TABLE)
            .where(eq(TRANSACTIONS_TABLE.c.user_id, user_id))
            .limit(limit=pagination.limit)
            .offset(offset=pagination.offset)
        )
        rows = (await self._session.execute(stmt)).all()
        return [self._load(row) for row in rows]

    def _load(self, row: Row[Any]) -> Transaction:
        return Transaction(
            id=row.id,
            user_id=row.user_id,
            party_rk=row.party_rk,
            merchant=row.merchant,
            category=row.category,
            transaction_rk=row.transaction_rk,
            merchant_type_code=row.merchant_type_code,
            real_transaction_datetime=row.real_transaction_datetime,
        )
