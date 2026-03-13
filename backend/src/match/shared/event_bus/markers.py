from typing import Generic, TypeVar

TRes = TypeVar("TRes")


class Request(Generic[TRes]): ...


class Notification: ...
