from dataclasses import dataclass
from datetime import datetime

from match import UserID
from match.modules.transactions.domain.transaction_id import TransactionID


@dataclass(frozen=True, slots=True)
class Transaction:
    id: TransactionID
    user_id: UserID
    party_rk: str
    merchant: str
    category: str
    transaction_rk: str
    merchant_type_code: str
    real_transaction_datetime: datetime
