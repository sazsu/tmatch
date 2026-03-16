import click
from dishka.integrations.click import setup_dishka as setup_dishka_click

from suggestions.entrypoint.config import Config
from suggestions.entrypoint.ioc.build_cli_container import build_cli_container
from suggestions.presentation.cli.cli_make_qdrant_collection import make_qdrant_collection
from suggestions.presentation.cli.cli_start_faststream_server import start_faststream_server
from suggestions.presentation.cli.cli_start_uvicorn_server import start_uvicorn_server

config = Config()
container = build_cli_container(config=config)


@click.group()
@click.pass_context
def main(context: click.Context) -> None:
    setup_dishka_click(container=container, context=context)


main.add_command(start_uvicorn_server, name="start-uvicorn-server")
main.add_command(start_faststream_server, name="start-faststream-server")
main.add_command(make_qdrant_collection, name="make-qdrant-collection")
