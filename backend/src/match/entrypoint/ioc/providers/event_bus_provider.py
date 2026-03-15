from dishka import Provider, Scope, WithParents, provide
from dishka.async_container import AsyncContainer

from match import Resolver
from match.entrypoint.event_bus.dispatcher import Dispatcher
from match.entrypoint.event_bus.registry import Registry
from match.entrypoint.event_bus.resolver import DishkaResolver
from match.modules.iam.application.operations.commands.delete_logo import (
    DeleteLogo,
    DeleteLogoHandler,
)
from match.modules.iam.application.operations.commands.login_user import (
    LoginUser,
    LoginUserHandler,
)
from match.modules.iam.application.operations.commands.update_logo import (
    UpdateLogo,
    UpdateLogoHandler,
)
from match.modules.iam.application.operations.commands.update_user import (
    UpdateUser,
    UpdateUserHandler,
)
from match.modules.iam.application.operations.queries.get_access_token import (
    GetAccessToken,
    GetAccessTokenHandler,
)
from match.modules.iam.application.operations.queries.get_current_user import (
    GetCurrentUser,
    GetCurrentUserHandler,
)
from match.modules.iam.domain.user_events import UserCreated
from match.modules.matching.application.operations.commands.make_swipe import (
    MakeSwipe,
    MakeSwipeHandler,
)
from match.modules.matching.application.operations.notifications.create_swipe_card import (
    UserCreatedHandler,
)
from match.modules.matching.application.operations.queries.get_incoming_likes import (
    GetIncomingLikes,
    GetIncomingLikesHandler,
)
from match.modules.matching.application.operations.queries.get_matches import (
    GetMatches,
    GetMatchesHandler,
)
from match.modules.matching.application.operations.queries.get_outgoing_likes import (
    GetOutgoingLikes,
    GetOutgoingLikesHandler,
)
from match.modules.matching.application.operations.queries.get_swipe_card import (
    GetSwipeCard,
    GetSwipeCardHandler,
)
from match.modules.matching.application.operations.queries.get_viewed_cards import (
    GetViewedCards,
    GetViewedCardsHandler,
)
from match.modules.messaging.application.operations.commands.create_chat import (
    CreateChat,
    CreateChatHandler,
)
from match.modules.messaging.application.operations.commands.send_message import (
    SendMessage,
    SendMessageHandler,
)
from match.modules.messaging.application.operations.queries.get_all_chats import (
    GetAllChats,
    GetAllChatsHandler,
)
from match.modules.messaging.application.operations.queries.get_all_messages import (
    GetAllMessages,
    GetAllMessagesHandler,
)
from match.modules.messaging.domain.message_events import MessageCreated
from match.presentation.http.sse_streaming import MessageCreatedSSEHandler


class HttpAppEventBusProvider(Provider):
    @provide(scope=Scope.APP, provides=Registry)
    def provide_registry(self) -> Registry:
        registry = Registry()

        # IAM
        registry.add_request_handler(LoginUser, LoginUserHandler)
        registry.add_request_handler(UpdateUser, UpdateUserHandler)
        registry.add_request_handler(GetAccessToken, GetAccessTokenHandler)
        registry.add_request_handler(GetCurrentUser, GetCurrentUserHandler)
        registry.add_request_handler(UpdateLogo, UpdateLogoHandler)
        registry.add_request_handler(DeleteLogo, DeleteLogoHandler)

        # Messaging
        registry.add_request_handler(CreateChat, CreateChatHandler)
        registry.add_request_handler(SendMessage, SendMessageHandler)
        registry.add_request_handler(GetAllChats, GetAllChatsHandler)
        registry.add_request_handler(GetAllMessages, GetAllMessagesHandler)
        registry.add_notification_handlers(MessageCreated, MessageCreatedSSEHandler)

        # Notification
        registry.add_notification_handlers(UserCreated, UserCreatedHandler)
        # Matching
        registry.add_request_handler(GetSwipeCard, GetSwipeCardHandler)
        registry.add_request_handler(MakeSwipe, MakeSwipeHandler)
        registry.add_request_handler(GetViewedCards, GetViewedCardsHandler)
        registry.add_request_handler(GetOutgoingLikes, GetOutgoingLikesHandler)
        registry.add_request_handler(GetIncomingLikes, GetIncomingLikesHandler)
        registry.add_request_handler(GetMatches, GetMatchesHandler)
        return registry

    @provide(scope=Scope.REQUEST, provides=WithParents[DishkaResolver])
    def provide_resolver(self, container: AsyncContainer) -> WithParents[DishkaResolver]:
        return DishkaResolver(container=container)

    @provide(scope=Scope.REQUEST, provides=WithParents[Dispatcher])
    def provide_dispatcher(
        self,
        resolver: Resolver,
        registry: Registry,
    ) -> WithParents[Dispatcher]:
        return Dispatcher(resolver=resolver, registry=registry)
