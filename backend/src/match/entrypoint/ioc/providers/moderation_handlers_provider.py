from aiogram import Bot
from dishka import Provider, Scope, provide, provide_all

from match.adapters.telegram import ComplaintNotifier
from match.entrypoint.config import Config
from match.modules.iam.application.ports.user_gateway import UserGateway
from match.modules.moderation.application.operations.file_complaint import (
    FileComplaintHandler,
)


class HttpModerationHandlersProvider(Provider):
    scope = Scope.REQUEST

    command_handlers = provide_all(FileComplaintHandler)

    @provide(scope=Scope.REQUEST, provides=ComplaintNotifier)
    def provide_complaint_notifier(
        self,
        bot: Bot,
        config: Config,
        user_gateway: UserGateway,
    ) -> ComplaintNotifier:
        return ComplaintNotifier(
            bot=bot,
            chat_id=config.telegram.chat_id,
            user_gateway=user_gateway,
        )
