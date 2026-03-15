from dishka import FromDishka
from dishka.integrations.fastapi import inject
from fastapi import APIRouter, Depends
from starlette.status import HTTP_201_CREATED

from match import Sender
from match.modules.transactions.application.operations.create_batch_transactions import (
    CreateBatchTransactions,
)
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse
from match.presentation.http.transactions.http_requests import CreateBatchTransactionsRequest

TRANSACTIONS_ROUTER = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
    dependencies=[Depends(OAUTH2_SCHEME)],
)


@TRANSACTIONS_ROUTER.post("/batch")
@inject
async def create_batch_transactions(
    request: CreateBatchTransactionsRequest, sender: FromDishka[Sender]
) -> OkResponse[None]:
    command = CreateBatchTransactions(transactions=request.transactions)
    await sender.send(command)
    return OkResponse(status=HTTP_201_CREATED, result=None)
