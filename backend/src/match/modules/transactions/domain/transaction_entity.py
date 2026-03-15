from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4

from match import UserID
from match.modules.transactions.domain.transaction_events import TransactionCreated
from match.modules.transactions.domain.transaction_id import TransactionID
from match.shared.entity import DomainEntity


@dataclass(kw_only=True)
class TransactionEntity(DomainEntity[TransactionID]):
    id: TransactionID = field(default_factory=lambda: TransactionID(uuid4()))
    user_id: UserID
    party_rk: str
    merchant: str
    category: str
    transaction_rk: str
    merchant_type_code: str
    real_transaction_datetime: datetime

    @classmethod
    def create(
        cls,
        user_id: UserID,
        party_rk: str,
        transaction_rk: str,
        real_transaction_datetime: datetime,
        merchant_type_code: str,
        merchant: str,
        category: str,
    ) -> "TransactionEntity":
        transaction = TransactionEntity(
            user_id=user_id,
            party_rk=party_rk,
            transaction_rk=transaction_rk,
            real_transaction_datetime=real_transaction_datetime,
            merchant_type_code=merchant_type_code,
            merchant=merchant,
            category=category,
        )
        notification = TransactionCreated(
            id=transaction.id,
            user_id=transaction.user_id,
            party_rk=transaction.party_rk,
            transaction_rk=transaction.transaction_rk,
            real_transaction_datetime=transaction.real_transaction_datetime,
            merchant_type_code=transaction.merchant_type_code,
            merchant=transaction.merchant,
            category=transaction.category,
        )
        transaction.add_notification(notification)
        return transaction
