from aiogram import Bot

from match import NotificationHandler
from match.modules.iam.application.ports.user_gateway import UserGateway
from match.modules.moderation.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.moderation.domain.complaint_events import ComplaintCreated


class ComplaintNotifier(NotificationHandler[ComplaintCreated]):
    def __init__(
        self,
        bot: Bot,
        chat_id: str,
        user_gateway: UserGateway,
    ) -> None:
        self._bot = bot
        self._chat_id = chat_id
        self._user_gateway = user_gateway

    async def handle(self, notification: ComplaintCreated) -> None:
        filed_user = await self._user_gateway.find_by_id(notification.filed_by)
        if filed_user is None:
            message = f"Not found: user with id: {notification.filed_by} not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        against_user = await self._user_gateway.find_by_id(notification.filed_against)
        if against_user is None:
            message = f"Not found: user with id: {notification.filed_against} not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        filed_name = filed_user.fullname or "—"
        filed_age = str(filed_user.age) if filed_user.age else "—"
        filed_gender = filed_user.gender.value if filed_user.gender else "—"
        filed_city = filed_user.city or "—"
        filed_email = filed_user.email or "—"

        against_name = against_user.fullname or "—"
        against_age = str(against_user.age) if against_user.age else "—"
        against_gender = against_user.gender.value if against_user.gender else "—"
        against_city = against_user.city or "—"
        against_email = against_user.email or "—"

        reason_emoji = {
            "inappropriate_photo": "🖼",
            "offensive_behavior": "😡",
            "spam": "📩",
            "fake_profile": "🎭",
            "other": "❓",
        }.get(notification.reason.value, "❓")

        text = (
            "🚨 <b>New Complaint</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{reason_emoji} <b>Reason:</b> "
            f"{notification.reason.value.replace('_', ' ').title()}\n"
            f"💬 <b>Message:</b> {notification.message or '—'}\n\n"
            "👤 <b>Filed by</b>\n"
            f"  ├ Name: {filed_name}\n"
            f"  ├ Age: {filed_age}\n"
            f"  ├ Gender: {filed_gender}\n"
            f"  ├ City: {filed_city}\n"
            f"  ├ Email: {filed_email}\n"
            f"  └ ID: <code>{notification.filed_by}</code>\n\n"
            "🎯 <b>Filed against</b>\n"
            f"  ├ Name: {against_name}\n"
            f"  ├ Age: {against_age}\n"
            f"  ├ Gender: {against_gender}\n"
            f"  ├ City: {against_city}\n"
            f"  ├ Email: {against_email}\n"
            f"  └ ID: <code>{notification.filed_against}</code>"
        )
        await self._bot.send_message(chat_id=self._chat_id, text=text, parse_mode="HTML")
