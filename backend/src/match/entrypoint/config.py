from os import environ as env

from pydantic import BaseModel, Field


class PostgresConfig(BaseModel):
    host: str = Field(alias="POSTGRES_HOST", default="localhost")
    port: str = Field(alias="POSTGRES_PORT", default="5432")
    login: str = Field(alias="POSTGRES_USER", default="postgres")
    password: str = Field(alias="POSTGRES_PASSWORD", default="postgres")
    database: str = Field(alias="POSTGRES_DB", default="postgres")


class JwtConfig(BaseModel):
    secret: str = Field(alias="JWT_SECRET", default="secret")
    algorithm: str = Field(alias="JWT_ALGORITHM", default="HS256")


class Config(BaseModel):
    postgres: PostgresConfig = Field(default_factory=lambda: PostgresConfig(**env))
    jwt: JwtConfig = Field(default_factory=lambda: JwtConfig(**env))
