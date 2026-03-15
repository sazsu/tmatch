import asyncio
import importlib
from typing import TYPE_CHECKING

import click
from dishka.integrations.click import inject

if TYPE_CHECKING:
    import types

    from faststream import FastStream


@click.command()
@click.option(
    "--target",
    default="suggestions.entrypoint.kafka:get_faststream_app",
    help="faststream app target",
)
@inject
def start_faststream_server(target: str) -> None:
    module_path, factory = target.rsplit(":", 1)
    module: types.ModuleType = importlib.import_module(module_path)
    app: FastStream = getattr(module, factory)()
    asyncio.run(app.run())
