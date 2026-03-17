from match.modules.transactions.application.operations.queries.get_transactions import (
    GetTransactions,
    GetTransactionsHandler,
)
from dishka import Provider, Scope, WithParents, provide
from dishka.async_container import AsyncContainer

from match import Resolver
from match.adapters.kafka.publishing_handlers import (
    SwipeCreatedHandler,
    TransactionCreatedHandler,
    UserInterestsChangedHandler,
)
from match.adapters.telegram import ComplaintNotifier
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
from match.modules.iam.application.operations.queries.get_user_by_id import (
    GetUserById,
    GetUserByIdHandler,
)
from match.modules.iam.domain.user_events import (
    UserAgeChanged,
    UserCityChanged,
    UserCreated,
    UserFullnameChanged,
    UserGenderChanged,
    UserInterestsChanged,
    UserLogoUrlChanged,
)
from match.modules.matching.application.operations.commands.make_swipe import (
    MakeSwipe,
    MakeSwipeHandler,
)
from match.modules.matching.application.operations.notifications.change_card_age import (
    ChangeCardAge,
)
from match.modules.matching.application.operations.notifications.change_card_city import (
    ChangeCardCity,
)
from match.modules.matching.application.operations.notifications.change_card_fullname import (
    ChangeCardFullname,
)
from match.modules.matching.application.operations.notifications.change_card_gender import (
    ChangeCardGender,
)
from match.modules.matching.application.operations.notifications.change_card_interests import (
    ChangeCardInterests,
)
from match.modules.matching.application.operations.notifications.change_card_logo_url import (
    ChangeCardLogoUrl,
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
from match.modules.matching.application.operations.queries.get_swipe_cards import (
    GetSwipeCards,
    GetSwipeCardsHandler,
)
from match.modules.matching.application.operations.queries.get_viewed_cards import (
    GetViewedCards,
    GetViewedCardsHandler,
)
from match.modules.matching.domain.match_events import MatchCreated
from match.modules.matching.domain.swipe_events import SwipeCreated
from match.modules.messaging.application.operations.commands.send_message import (
    SendMessage,
    SendMessageHandler,
)
from match.modules.messaging.application.operations.notifications.create_chat_on_match import (
    CreateChatOnMatch,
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
from match.modules.moderation.application.operations.file_complaint import (
    FileComplaint,
    FileComplaintHandler,
)
from match.modules.moderation.domain.complaint_events import ComplaintCreated
from match.modules.transactions.application.operations.commands.create_batch_transactions import (  # noqa: E501
    CreateBatchTransactionHandler,
    CreateBatchTransactions,
)
from match.modules.transactions.domain.transaction_events import TransactionCreated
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
        registry.add_request_handler(GetUserById, GetUserByIdHandler)
        registry.add_request_handler(UpdateLogo, UpdateLogoHandler)
        registry.add_request_handler(DeleteLogo, DeleteLogoHandler)

        # Messaging
        registry.add_request_handler(SendMessage, SendMessageHandler)
        registry.add_request_handler(GetAllChats, GetAllChatsHandler)
        registry.add_request_handler(GetAllMessages, GetAllMessagesHandler)
        registry.add_notification_handlers(MessageCreated, MessageCreatedSSEHandler)
        registry.add_notification_handlers(MatchCreated, CreateChatOnMatch)
        registry.add_notification_handlers(TransactionCreated)

        # Notification
        registry.add_notification_handlers(UserCreated, UserCreatedHandler)
        registry.add_notification_handlers(UserAgeChanged, ChangeCardAge)
        registry.add_notification_handlers(UserCityChanged, ChangeCardCity)
        registry.add_notification_handlers(UserFullnameChanged, ChangeCardFullname)
        registry.add_notification_handlers(UserGenderChanged, ChangeCardGender)
        registry.add_notification_handlers(
            UserInterestsChanged, ChangeCardInterests, UserInterestsChangedHandler
        )
        registry.add_notification_handlers(UserLogoUrlChanged, ChangeCardLogoUrl)
        registry.add_notification_handlers(TransactionCreated, TransactionCreatedHandler)
        registry.add_notification_handlers(SwipeCreated, SwipeCreatedHandler)

        # Transactions
        registry.add_request_handler(CreateBatchTransactions, CreateBatchTransactionHandler)
        registry.add_request_handler(GetTransactions, GetTransactionsHandler)
        # Moderation
        registry.add_request_handler(FileComplaint, FileComplaintHandler)
        registry.add_notification_handlers(ComplaintCreated, ComplaintNotifier)
        # Matching
        registry.add_request_handler(GetSwipeCard, GetSwipeCardHandler)
        registry.add_request_handler(GetSwipeCards, GetSwipeCardsHandler)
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
