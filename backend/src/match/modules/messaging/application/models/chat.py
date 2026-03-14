from dataclasses import dataclass
from datetime import datetime

from match import UserID
from match.modules.messaging.domain.chat_id import ChatID


@dataclass(slots=True, frozen=True)
class Chat:
    id: ChatID
    chat_owner: UserID
    chat_member: UserID
    created_at: datetime
