from dataclasses import dataclass

from match.modules.messaging.domain.chat_id import ChatID
from match.modules.messaging.domain.message_id import MessageID


@dataclass(slots=True, frozen=True)
class CreateChatResponse:
    chat_id: ChatID


@dataclass(slots=True, frozen=True)
class SendMessageResponse:
    message_id: MessageID
