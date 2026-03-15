from pydantic import BaseModel, Field

from match.modules.transactions.application.operations.create_batch_transactions import (
    TransactionRequest,
)


class CreateBatchTransactionsRequest(BaseModel):
    transactions: list[TransactionRequest] = Field(min_length=1, max_length=1000)
