from dataclasses import dataclass
from datetime import datetime

from match import UserID
from match.modules.messaging.domain.chat_id import ChatID
from match.modules.messaging.domain.message_id import MessageID


@dataclass(slots=True, frozen=True)
class Message:
    id: MessageID
    chat_id: ChatID
    owner_id: UserID
    content: str
    created_at: datetime
