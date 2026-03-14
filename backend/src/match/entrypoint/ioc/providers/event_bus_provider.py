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
from match.modules.matching.application.operations.notification_handlers.on_user_created import (  # noqa: E501
    UserCreatedHandler,
)


class HttpAppEventBusProvider(Provider):
    @provide(scope=Scope.APP, provides=Registry)
    def provide_registry(self) -> Registry:
        registry = Registry()
        registry.add_request_handler(LoginUser, LoginUserHandler)
        registry.add_request_handler(UpdateUser, UpdateUserHandler)
        registry.add_request_handler(GetAccessToken, GetAccessTokenHandler)
        registry.add_request_handler(GetCurrentUser, GetCurrentUserHandler)
        registry.add_request_handler(UpdateLogo, UpdateLogoHandler)
        registry.add_request_handler(DeleteLogo, DeleteLogoHandler)
        registry.add_notification_handlers(UserCreated, UserCreatedHandler)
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
