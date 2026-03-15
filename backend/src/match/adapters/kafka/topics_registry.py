from match import Notification


class NotificationTopicsRegistry:
    topics: dict[type[Notification], list[str]]

    def __init__(self) -> None:
        self.topics = {}

    def add_notification_topics(self, notification: type[Notification], *topics: str) -> None:
        self.topics.setdefault(notification, []).extend(topics)

    def get_notification_topics(self, notification: type[Notification]) -> list[str]:
        topics = self.topics.get(notification)
        if topics is None:
            raise KeyError(f"No topics registered for notificaction: '{notification}'")
        return topics
