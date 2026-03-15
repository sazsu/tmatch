from dishka import Provider, Scope, provide, provide_all

from match import IdenityProvder
from match.modules.iam.application.operations.commands.delete_logo import DeleteLogoHandler
from match.modules.iam.application.operations.commands.login_user import LoginUserHandler
from match.modules.iam.application.operations.commands.update_logo import UpdateLogoHandler
from match.modules.iam.application.operations.commands.update_user import UpdateUserHandler
from match.modules.iam.application.operations.queries.get_access_token import (
    GetAccessTokenHandler,
)
from match.modules.iam.application.operations.queries.get_current_user import (
    GetCurrentUserHandler,
)
from match.modules.iam.application.operations.queries.get_user_by_id import (
    GetUserByIdHandler,
)
from match.modules.iam.application.ports.token_context import TokenContext
from match.modules.iam.application.ports.user_gateway import UserGateway


class HttpIamHandlersProvider(Provider):
    scope = Scope.REQUEST
    command_handlers = provide_all(
        UpdateLogoHandler,
        LoginUserHandler,
        UpdateUserHandler,
        UpdateUserHandler,
        DeleteLogoHandler,
    )

    @provide(scope=Scope.REQUEST, provides=GetCurrentUserHandler)
    def provide_get_current_user_handler(
        self,
        user_gateway: UserGateway,
        identity_provider: IdenityProvder,
    ) -> GetCurrentUserHandler:
        return GetCurrentUserHandler(
            user_gateway=user_gateway, identity_provider=identity_provider
        )

    @provide(scope=Scope.REQUEST, provides=GetUserByIdHandler)
    def provide_get_user_by_id_handler(
        self,
        user_gateway: UserGateway,
        identity_provider: IdenityProvder,
    ) -> GetUserByIdHandler:
        return GetUserByIdHandler(
            user_gateway=user_gateway, identity_provider=identity_provider
        )

    @provide(scope=Scope.REQUEST, provides=GetAccessTokenHandler)
    def provide_get_access_token_handler(
        self, token_context: TokenContext, user_gateway: UserGateway
    ) -> GetAccessTokenHandler:
        return GetAccessTokenHandler(token_context=token_context, user_gateway=user_gateway)
