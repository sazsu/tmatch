from collections.abc import Iterable
from typing import Any

from suggestions import HandleNext, NotificationHandler, Pipeline, RequestHandler


def build_pipeline_behaviors_chain(
    handler: RequestHandler | NotificationHandler,
    behaviors: Iterable[Pipeline],
) -> HandleNext:
    current_behavior: HandleNext = handler.handle

    for behavior in behaviors:
        current_behavior = _wrap_with_behavior(behavior, current_behavior)

    return current_behavior


def _wrap_with_behavior(
    behavior: Pipeline,
    handle_next: HandleNext,
) -> HandleNext:
    async def wrapped_handler(request: Any) -> Any:
        return await behavior.handle(request, handle_next)

    return wrapped_handler
