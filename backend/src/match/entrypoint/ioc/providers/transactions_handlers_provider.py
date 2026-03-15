from dishka import Provider, Scope, provide_all

from match.modules.transactions.application.operations.create_batch_transactions import (
    CreateBatchTransactionHandler,
)


class HttpTransactionsHandlersProvider(Provider):
    scope = Scope.REQUEST

    command_handlers = provide_all(CreateBatchTransactionHandler)
