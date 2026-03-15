from fastapi import FastAPI

from match.presentation.http.http_healthcheck_router import HEALTHCHECK_ROUTER
from match.presentation.http.iam.http_auth_router import AUTH_ROUTER
from match.presentation.http.iam.http_users_router import USERS_ROUTER
from match.presentation.http.matching.http_cards_router import CARDS_ROUTER
from match.presentation.http.matching.http_matches_router import MATCHES_ROUTER
from match.presentation.http.matching.http_swipes_router import SWIPES_ROUTER
from match.presentation.http.messaging.http_chats_router import CHATS_ROUTER
from match.presentation.http.messaging.http_messages_router import MESSAGES_ROUTER
from match.presentation.http.moderation.http_moderation_router import COMPLAINTS_ROUTER
from match.presentation.http.transactions.http_transactions_router import TRANSACTIONS_ROUTER


def setup_http_routers(app: FastAPI) -> None:
    app.include_router(router=HEALTHCHECK_ROUTER)
    app.include_router(router=AUTH_ROUTER, prefix="/api/v1")
    app.include_router(router=USERS_ROUTER, prefix="/api/v1")
    app.include_router(router=CARDS_ROUTER, prefix="/api/v1")
    app.include_router(router=SWIPES_ROUTER, prefix="/api/v1")
    app.include_router(router=MATCHES_ROUTER, prefix="/api/v1")
    app.include_router(router=CHATS_ROUTER, prefix="/api/v1")
    app.include_router(router=MESSAGES_ROUTER, prefix="/api/v1")
    app.include_router(router=COMPLAINTS_ROUTER, prefix="/api/v1")
    app.include_router(router=TRANSACTIONS_ROUTER, prefix="/api/v1")
