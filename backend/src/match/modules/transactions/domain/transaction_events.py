from dataclasses import dataclass
from datetime import datetime

from match import Notification, UserID
from match.modules.transactions.domain.transaction_id import TransactionID


@dataclass(frozen=True, slots=True)
class TransactionCreated(Notification):
    id: TransactionID
    user_id: UserID
    party_rk: str
    merchant: str
    category: str
    transaction_rk: str
    merchant_type_code: str
    real_transaction_datetime: datetime
