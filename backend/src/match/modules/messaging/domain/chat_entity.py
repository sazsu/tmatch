from dataclasses import dataclass, field
from uuid import uuid4

from match import DomainEntity, UserID
from match.modules.messaging.domain.chat_events import ChatCreated
from match.modules.messaging.domain.chat_id import ChatID


@dataclass(kw_only=True)
class ChatEntity(DomainEntity[ChatID]):
    id: ChatID = field(default_factory=lambda: ChatID(uuid4()))
    chat_owner: UserID
    chat_member: UserID

    @staticmethod
    def create_chat(owner: UserID, member: UserID) -> "ChatEntity":
        chat = ChatEntity(chat_owner=owner, chat_member=member)
        notification = ChatCreated(id=chat.id, chat_owner=owner, chat_member=member)
        chat.add_notification(event=notification)
        return chat
