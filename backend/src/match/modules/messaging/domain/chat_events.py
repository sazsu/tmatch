from dataclasses import dataclass

from match import Notification, UserID
from match.modules.messaging.domain.chat_id import ChatID


@dataclass(slots=True, frozen=True)
class ChatCreated(Notification):
    id: ChatID
    chat_owner: UserID
    chat_member: UserID
