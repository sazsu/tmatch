from pydantic import BaseModel, Field

from match.modules.transactions.application.operations.commands.create_batch_transactions import (  # noqa: E501
    TransactionRequest,
)


class CreateBatchTransactionsRequest(BaseModel):
    transactions: list[TransactionRequest] = Field(min_length=1, max_length=1000)
