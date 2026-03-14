from dishka import Provider, Scope, provide_all

from match.modules.matching.application.operations.notification_handlers.on_user_created import (  # noqa: E501
    UserCreatedHandler,
)
from match.modules.matching.application.operations.queries.get_swipe_stack import (
    GetSwipeStackHandler,
)


class HttpMatchingHandlersProvider(Provider):
    scope = Scope.REQUEST
    query_handlers = provide_all(
        GetSwipeStackHandler,
    )
    notification_handlers = provide_all(
        UserCreatedHandler,
    )
