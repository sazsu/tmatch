from pathlib import Path

import click
from alembic.config import Config as AlembicConfig
from dishka.integrations.click import setup_dishka as setup_dishka_click

from match.entrypoint.config import Config
from match.entrypoint.ioc.build_cli_container import build_cli_container
from match.presentation.cli.cli_make_sql_migration import make_sql_migration
from match.presentation.cli.cli_start_uvicorn_server import start_uvicorn_server
from match.presentation.cli.cli_upgrade_sql_migration import upgrade_sql_migration

config = Config()
alembic_config = AlembicConfig()
alembic_config.set_main_option(
    name="script_location",
    value=str(Path(__file__).parent.parent / "adapters" / "persistence" / "alembic"),
)
container = build_cli_container(config=config, alembic=alembic_config)


@click.group()
@click.pass_context
def main(context: click.Context) -> None:
    setup_dishka_click(context=context, container=container)


main.add_command(make_sql_migration, name="make-sql-migration")
main.add_command(upgrade_sql_migration, name="upgrade-sql-migration")
main.add_command(start_uvicorn_server, name="start-uvicorn-server")
