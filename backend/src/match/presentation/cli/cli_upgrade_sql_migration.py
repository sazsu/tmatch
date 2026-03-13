import click
from alembic.command import upgrade as upgrade_migration
from alembic.config import Config as AlembicConfig
from dishka import FromDishka
from dishka.integrations.click import inject


@click.command()
@click.option("--revision", default="head", help="alembic revision")
@inject
def upgrade_sql_migration(revision: str, alembic_config: FromDishka[AlembicConfig]) -> None:
    upgrade_migration(config=alembic_config, revision=revision)
