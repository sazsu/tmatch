import click
import uvicorn
from dishka.integrations.click import inject


@click.command()
@click.option("--port", default="8000", help="uvicorn port")
@click.option("--host", default="0.0.0.0", help="uvicorn host")  # noqa
@click.option(
    "--target",
    default="match.entrypoint.http:get_fastapi_app",
    help="asgi app target",
)
@inject
def start_uvicorn_server(port: str, host: str, target: str) -> None:
    uvicorn.run(app=target, host=host, port=int(port))
