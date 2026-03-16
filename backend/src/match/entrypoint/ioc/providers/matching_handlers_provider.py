from dishka import Provider, Scope, provide_all

from match.modules.matching.application.operations.commands.make_swipe import (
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
    GetIncomingLikesHandler,
)
from match.modules.matching.application.operations.queries.get_matches import (
    GetMatchesHandler,
)
from match.modules.matching.application.operations.queries.get_outgoing_likes import (
    GetOutgoingLikesHandler,
)
from match.modules.matching.application.operations.queries.get_swipe_card import (
    GetSwipeCardHandler,
)
from match.modules.matching.application.operations.queries.get_swipe_cards import (
    GetSwipeCardsHandler,
)
from match.modules.matching.application.operations.queries.get_viewed_cards import (
    GetViewedCardsHandler,
)


class HttpMatchingHandlersProvider(Provider):
    scope = Scope.REQUEST
    command_handlers = provide_all(
        MakeSwipeHandler,
    )
    query_handlers = provide_all(
        GetSwipeCardHandler,
        GetSwipeCardsHandler,
        GetOutgoingLikesHandler,
        GetIncomingLikesHandler,
        GetMatchesHandler,
        GetViewedCardsHandler,
    )
    notification_handlers = provide_all(
        UserCreatedHandler,
        ChangeCardAge,
        ChangeCardCity,
        ChangeCardFullname,
        ChangeCardGender,
        ChangeCardInterests,
        ChangeCardLogoUrl,
    )
