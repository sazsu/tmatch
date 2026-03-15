from dishka import AsyncContainer, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from match.entrypoint.config import Config
from match.entrypoint.ioc.providers.config_provider import HttpAppConfigProvider
from match.entrypoint.ioc.providers.event_bus_provider import (
    HttpAppEventBusProvider,
)
from match.entrypoint.ioc.providers.iam_handlers_provider import HttpIamHandlersProvider
from match.entrypoint.ioc.providers.infrastructure_provider import (
    HttpAppInfrastructureProvider,
)
from match.entrypoint.ioc.providers.matching_handlers_provider import (
    HttpMatchingHandlersProvider,
)
from match.entrypoint.ioc.providers.messaging_handlers_provider import (
    HttpMessagingHandlersProvider,
)
from match.entrypoint.ioc.providers.moderation_handlers_provider import (
    HttpModerationHandlersProvider,
)
from match.entrypoint.ioc.providers.transactions_handlers_provider import (
    HttpTransactionsHandlersProvider,
)


def build_fastapi_container(config: Config) -> AsyncContainer:
    container = make_async_container(
        FastapiProvider(),
        HttpAppConfigProvider(),
        HttpAppInfrastructureProvider(),
        HttpAppEventBusProvider(),
        HttpIamHandlersProvider(),
        HttpMessagingHandlersProvider(),
        HttpMatchingHandlersProvider(),
        HttpModerationHandlersProvider(),
        HttpTransactionsHandlersProvider(),
        context={Config: config},
    )
    return container
