import click

from suggestions.entrypoint.config import Config
from suggestions.presentation.cli.cli_start_faststream_server import start_faststream_server
from suggestions.presentation.cli.cli_start_uvicorn_server import start_uvicorn_server

config = Config()


@click.group()
@click.pass_context
def main(context: click.Context) -> None: ...


main.add_command(start_uvicorn_server, name="start-uvicorn-server")
main.add_command(start_faststream_server, name="start-faststream-server")
