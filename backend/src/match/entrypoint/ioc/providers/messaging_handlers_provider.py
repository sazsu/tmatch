from dishka import Provider, Scope, provide_all

from match.modules.messaging.application.operations.commands.create_chat import (
    CreateChatHandler,
)
from match.modules.messaging.application.operations.commands.send_message import (
    SendMessageHandler,
)
from match.modules.messaging.application.operations.queries.get_all_chats import (
    GetAllChatsHandler,
)
from match.modules.messaging.application.operations.queries.get_all_messages import (
    GetAllMessagesHandler,
)
from match.presentation.http.sse_streaming import MessageCreatedSSEHandler


class HttpMessagingHandlersProvider(Provider):
    scope = Scope.REQUEST

    handlers = provide_all(
        CreateChatHandler,
        SendMessageHandler,
        GetAllChatsHandler,
        GetAllMessagesHandler,
        MessageCreatedSSEHandler,
    )
