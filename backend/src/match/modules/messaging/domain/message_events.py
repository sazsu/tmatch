from dataclasses import dataclass

from match import Notification, UserID
from match.modules.messaging.domain.chat_id import ChatID
from match.modules.messaging.domain.message_id import MessageID


@dataclass(slots=True, frozen=True)
class MessageCreated(Notification):
    id: MessageID
    chat_id: ChatID
    owner_id: UserID
    content: str
