import click
from alembic.command import revision as make_migration
from alembic.config import Config as AlembicConfig
from dishka import FromDishka
from dishka.integrations.click import inject


@click.command()
@click.option("--message", help="message for makeing migartion")
@inject
def make_sql_migration(message: str | None, alembic_config: FromDishka[AlembicConfig]) -> None:
    make_migration(config=alembic_config, autogenerate=True, message=message)
