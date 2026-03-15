from typing import TypeVar

from suggestions import (
    Notification,
    Publisher,
    Request,
    Resolver,
    Sender,
)
from suggestions.entrypoint.event_bus.chaining import build_pipeline_behaviors_chain
from suggestions.entrypoint.event_bus.registry import Registry

TRes = TypeVar("TRes")


class Dispatcher(Sender, Publisher):
    def __init__(self, resolver: Resolver, registry: Registry) -> None:
        self._resolver = resolver
        self._registry = registry

    async def send(self, request: Request[TRes]) -> TRes:
        request_type = type(request)

        handler_class = self._registry.get_request_handler(request_type)

        if not handler_class:
            raise KeyError

        handler = await self._resolver.resolve(handler_class)
        behaviors = [
            await self._resolver.resolve(behavior_type)
            for behavior_type in self._registry.get_pipeline_behaviors(
                request_type,
            )
        ]
        handle_next = build_pipeline_behaviors_chain(handler, behaviors)

        return await handle_next(request)  # type: ignore

    async def publish(self, notification: Notification) -> None:
        notification_type = type(notification)

        handler_classes = self._registry.get_notification_handlers(
            notification_type,
        )
        for handler_class in handler_classes:
            handler = await self._resolver.resolve(handler_class)
            behaviors = [
                await self._resolver.resolve(behavior_type)
                for behavior_type in self._registry.get_pipeline_behaviors(
                    notification_type,
                )
            ]
            handle_next = build_pipeline_behaviors_chain(handler, behaviors)

            await handle_next(notification)
