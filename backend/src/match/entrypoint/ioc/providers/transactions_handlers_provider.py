from dishka import Provider, Scope, provide_all

from match.modules.transactions.application.operations.commands.create_batch_transactions import (  # noqa: E501
    CreateBatchTransactionHandler,
)
from match.modules.transactions.application.operations.queries.get_transactions import (
    GetTransactionsHandler,
)


class HttpTransactionsHandlersProvider(Provider):
    scope = Scope.REQUEST

    command_handlers = provide_all(CreateBatchTransactionHandler)
    query_handlers = provide_all(GetTransactionsHandler)
