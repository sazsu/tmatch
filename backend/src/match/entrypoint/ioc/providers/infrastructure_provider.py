from collections.abc import AsyncIterable

from aiobotocore.session import AioSession, get_session  # type: ignore
from aiogram import Bot
from dishka import Provider, Scope, WithParents, alias, decorate, provide
from faststream.kafka import KafkaBroker
from faststream.security import SASLScram512
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from starlette.requests import Request
from types_aiobotocore_s3.client import S3Client

from match import Commiter
from match.adapters.kafka.publishing_handlers import (
    SwipeCreatedHandler,
    TransactionCreatedHandler,
    UserInterestsChangedHandler,
)
from match.adapters.persistence.s3_image_gateway import S3ImageGateway
from match.adapters.persistence.sql_chat_gateway import SqlChatGateway
from match.adapters.persistence.sql_chat_repository import SqlChatRepository
from match.adapters.persistence.sql_complaint_repository import SqlComplaintRepository
from match.adapters.persistence.sql_match_gateway import (
    DecoratedSqlMatchGateway,
    SqlMatchGateway,
)
from match.adapters.persistence.sql_match_repository import SqlMatchRepository
from match.adapters.persistence.sql_message_gateway import SqlMessageGateway
from match.adapters.persistence.sql_message_repository import SqlMessageRepository
from match.adapters.persistence.sql_swipe_card_acl import SqlSwipeCardACL
from match.adapters.persistence.sql_swipe_card_gateway import (
    DecoratedSqlSwipeCardGateway,
    SqlSwipeCardGateway,
)
from match.adapters.persistence.sql_swipe_card_repository import SqlSwipeCardRepository
from match.adapters.persistence.sql_swipe_gateway import (
    DecoratedSqlSwipeGateway,
    SqlSwipeGateway,
)
from match.adapters.persistence.sql_swipe_repository import SqlSwipeRepository
from match.adapters.persistence.sql_transaction_gateway import SqlTransactionGateway
from match.adapters.persistence.sql_transaction_repository import SqlTransactionRepository
from match.adapters.persistence.sql_user_acl import SqlUserACL
from match.adapters.persistence.sql_user_gateway import DecoratedSqlUserGateway, SqlUserGateway
from match.adapters.persistence.sql_user_repository import SqlUserRepository
from match.adapters.recomendation_gateway import MlRecomendationGateway
from match.adapters.token_context import JwtTokenContext
from match.entrypoint.config import Config
from match.modules.iam.application.ports.user_gateway import UserGateway
from match.modules.matching.application.ports.match_gateway import MatchGateway
from match.modules.matching.application.ports.swipe_card_gateway import SwipeCardGateway
from match.modules.matching.application.ports.swipe_gateway import SwipeGateway
from match.modules.transactions.application.ports.transaction_gateway import TransactionGateway
from match.presentation.http.http_identity_provider import HttpIdentityProvider
from match.presentation.http.sse_streaming import SSEBroker


class HttpAppInfrastructureProvider(Provider):
    @provide(scope=Scope.APP, provides=KafkaBroker)
    async def kafka_broker(self, config: Config) -> AsyncIterable[KafkaBroker]:
        broker = KafkaBroker(
            f"{config.kafka.host}:{config.kafka.port}",
            security=SASLScram512(
                username=config.kafka.username, password=config.kafka.password
            ),
        )
        await broker.connect()
        yield broker
        await broker.stop()

    @provide(scope=Scope.REQUEST, provides=SwipeCreatedHandler)
    def swipe_created_handler(
        self, kafka_broker: KafkaBroker, swipe_card_gateway: SqlSwipeCardGateway
    ) -> SwipeCreatedHandler:
        return SwipeCreatedHandler(kafka_broker=kafka_broker, card_gateway=swipe_card_gateway)

    @provide(scope=Scope.REQUEST, provides=UserInterestsChangedHandler)
    def user_interests_changed_handler(
        self, kafka_broker: KafkaBroker
    ) -> UserInterestsChangedHandler:
        return UserInterestsChangedHandler(kafka_broker=kafka_broker)

    @provide(scope=Scope.REQUEST, provides=TransactionCreatedHandler)
    def transaction_created_handler(
        self, kafka_broker: KafkaBroker
    ) -> TransactionCreatedHandler:
        return TransactionCreatedHandler(kafka_broker=kafka_broker)

    @provide(scope=Scope.APP, provides=AioSession)
    def aiobotocore_session(self) -> AioSession:
        return get_session()

    @provide(scope=Scope.APP, provides=S3Client)
    async def s3_client(
        self, config: Config, aiobotocore_session: AioSession
    ) -> AsyncIterable[S3Client]:
        async with aiobotocore_session.create_client(
            "s3",
            endpoint_url=config.s3.endpoint_url,
            aws_access_key_id=config.s3.access_key,
            aws_secret_access_key=config.s3.secret_key,
        ) as _client:
            yield _client

    @provide(scope=Scope.APP, provides=AsyncEngine)
    def sqla_engine(self, config: Config) -> AsyncEngine:
        return create_async_engine(
            f"postgresql+psycopg://{config.postgres.login}:{config.postgres.password}"
            f"@{config.postgres.host}:{config.postgres.port}/{config.postgres.database}",
        )

    @provide(scope=Scope.APP, provides=async_sessionmaker[AsyncSession])
    def sa_connectionmaker(self, engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
        return async_sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)

    @provide(scope=Scope.REQUEST, provides=AsyncSession)
    async def sa_session(
        self, sessionmaker: async_sessionmaker[AsyncSession]
    ) -> AsyncIterable[AsyncSession]:
        async with sessionmaker() as session:
            yield session

    @provide(scope=Scope.REQUEST, provides=WithParents[HttpIdentityProvider])
    def identity_provider(
        self, request: Request, token_context: JwtTokenContext
    ) -> WithParents[HttpIdentityProvider]:
        return HttpIdentityProvider(request=request, token_context=token_context)

    @provide(scope=Scope.APP, provides=WithParents[JwtTokenContext])
    def jwt_token_context(self, config: Config) -> WithParents[JwtTokenContext]:
        return JwtTokenContext(secret=config.jwt.secret, algorithm=config.jwt.algorithm)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlUserGateway])
    def user_gateway(self, session: AsyncSession) -> WithParents[SqlUserGateway]:
        return SqlUserGateway(session=session)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlUserRepository])
    def user_repository(self, session: AsyncSession) -> WithParents[SqlUserRepository]:
        return SqlUserRepository(session=session)

    @provide(scope=Scope.REQUEST, provides=WithParents[S3ImageGateway])
    def image_gateway(
        self, s3_client: S3Client, config: Config
    ) -> WithParents[S3ImageGateway]:
        return S3ImageGateway(s3_client=s3_client, bucket_name=config.s3.bucket_name)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlSwipeCardRepository])
    def swipe_card_repository(
        self, session: AsyncSession
    ) -> WithParents[SqlSwipeCardRepository]:
        return SqlSwipeCardRepository(session=session)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlSwipeCardGateway])
    def swipe_card_gateway(self, session: AsyncSession) -> WithParents[SqlSwipeCardGateway]:
        return SqlSwipeCardGateway(session=session)

    @decorate
    def decorate_swipe_card_gateway(
        self, swipe_card_gateway: SwipeCardGateway, image_gateway: S3ImageGateway
    ) -> SwipeCardGateway:
        return DecoratedSqlSwipeCardGateway(
            swipe_card_gateway=swipe_card_gateway, image_gateway=image_gateway
        )

    @decorate
    def decorate_user_gateway(
        self, user_gateway: UserGateway, image_gateway: S3ImageGateway
    ) -> UserGateway:
        return DecoratedSqlUserGateway(user_gateway=user_gateway, image_gateway=image_gateway)

    commiter = alias(source=AsyncSession, provides=Commiter)

    @provide(scope=Scope.APP, provides=Bot)
    def telegram_bot(self, config: Config) -> Bot:
        return Bot(token=config.telegram.token)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlComplaintRepository])
    def complaint_repository(
        self, session: AsyncSession
    ) -> WithParents[SqlComplaintRepository]:
        return SqlComplaintRepository(session=session)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlUserACL])
    def user_acl(self, session: AsyncSession) -> WithParents[SqlUserACL]:
        return SqlUserACL(session=session)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlSwipeCardACL])
    def swipe_card_acl(self, session: AsyncSession) -> WithParents[SqlSwipeCardACL]:
        return SqlSwipeCardACL(session=session)

    @provide(scope=Scope.APP, provides=SSEBroker)
    def sse_broker(self) -> SSEBroker:
        return SSEBroker()

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlChatRepository])
    def chat_repository(self, session: AsyncSession) -> WithParents[SqlChatRepository]:
        return SqlChatRepository(session=session)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlMessageRepository])
    def message_repository(self, session: AsyncSession) -> WithParents[SqlMessageRepository]:
        return SqlMessageRepository(session=session)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlChatGateway])
    def chat_gateway(self, session: AsyncSession) -> WithParents[SqlChatGateway]:
        return SqlChatGateway(session=session)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlMessageGateway])
    def message_gateway(self, session: AsyncSession) -> WithParents[SqlMessageGateway]:
        return SqlMessageGateway(session=session)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlSwipeRepository])
    def swipe_repository(self, session: AsyncSession) -> WithParents[SqlSwipeRepository]:
        return SqlSwipeRepository(session=session)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlMatchRepository])
    def match_repository(self, session: AsyncSession) -> WithParents[SqlMatchRepository]:
        return SqlMatchRepository(session=session)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlSwipeGateway])
    def swipe_gateway(self, session: AsyncSession) -> WithParents[SqlSwipeGateway]:
        return SqlSwipeGateway(session=session)

    @decorate
    def decorate_swipe_gateway(
        self, swipe_gateway: SwipeGateway, image_gateway: S3ImageGateway
    ) -> SwipeGateway:
        return DecoratedSqlSwipeGateway(
            swipe_gateway=swipe_gateway, image_gateway=image_gateway
        )

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlTransactionRepository])
    def transaction_repository(
        self, session: AsyncSession
    ) -> WithParents[SqlTransactionRepository]:
        return SqlTransactionRepository(session=session)

    @provide(scope=Scope.REQUEST, provides=WithParents[SqlMatchGateway])
    def match_gateway(self, session: AsyncSession) -> WithParents[SqlMatchGateway]:
        return SqlMatchGateway(session=session)

    @decorate
    def decorate_match_gateway(
        self, match_gateway: MatchGateway, image_gateway: S3ImageGateway
    ) -> MatchGateway:
        return DecoratedSqlMatchGateway(
            match_gateway=match_gateway, image_gateway=image_gateway
        )

    @provide(scope=Scope.APP, provides=AsyncClient)
    async def httpx_client(self) -> AsyncIterable[AsyncClient]:
        async with AsyncClient() as client:
            yield client

    @provide(scope=Scope.APP, provides=WithParents[MlRecomendationGateway])
    def ml_recomendation_gateway(
        self, client: AsyncClient, config: Config
    ) -> WithParents[MlRecomendationGateway]:
        return MlRecomendationGateway(client=client, base_url=config.ml_service.url)

    @provide(scope=Scope.REQUEST, provides=WithParents[TransactionGateway])
    def transaction_gateway(self, session: AsyncSession) -> WithParents[TransactionGateway]:
        return SqlTransactionGateway(session=session)
