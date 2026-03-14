from dataclasses import dataclass, field
from uuid import uuid4

from match import DomainEntity, UserID
from match.modules.messaging.domain.chat_id import ChatID
from match.modules.messaging.domain.message_events import MessageCreated
from match.modules.messaging.domain.message_id import MessageID


@dataclass(kw_only=True)
class MessageEntity(DomainEntity[MessageID]):
    id: MessageID = field(default_factory=lambda: MessageID(uuid4()))
    chat_id: ChatID
    owner_id: UserID
    content: str

    @staticmethod
    def create_message(chat_id: ChatID, owner: UserID, content: str) -> "MessageEntity":
        message = MessageEntity(chat_id=chat_id, owner_id=owner, content=content)
        notification = MessageCreated(
            id=message.id, chat_id=chat_id, owner_id=owner, content=content
        )
        message.add_notification(event=notification)
        return message
