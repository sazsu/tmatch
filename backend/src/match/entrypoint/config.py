from os import environ as env

from authlib.integrations.starlette_client import OAuth
from pydantic import BaseModel, ConfigDict, Field

OAUTH = OAuth()

OAUTH.register(
    name="google",
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_id=env.get("GOOGLE_CLIENT_ID"),
    client_secret=env.get("GOOGLE_CLIENT_SECRET"),
    client_kwargs={"scope": "openid email profile"},
)


OAUTH.register(
    name="yandex",
    client_id=env.get("YANDEX_CLIENT_ID"),
    client_secret=env.get("YANDEX_CLIENT_SECRET"),
    authorize_url="https://oauth.yandex.ru/authorize",
    access_token_url="https://oauth.yandex.ru/token",
    userinfo_endpoint="https://login.yandex.ru/info",
    client_kwargs={"scope": "login:email"},
)


OAUTH.register(
    name="github",
    access_token_url="https://github.com/login/oauth/access_token",
    authorize_url="https://github.com/login/oauth/authorize",
    api_base_url="https://api.github.com/",
    client_id=env.get("GITHUB_CLIENT_ID"),
    client_secret=env.get("GITHUB_CLIENT_SECRET"),
    client_kwargs={"scope": "read:user user:email"},
)


class PostgresConfig(BaseModel):
    host: str = Field(alias="POSTGRES_HOST", default="localhost")
    port: str = Field(alias="POSTGRES_PORT", default="5432")
    login: str = Field(alias="POSTGRES_USER", default="postgres")
    password: str = Field(alias="POSTGRES_PASSWORD", default="postgres")
    database: str = Field(alias="POSTGRES_DB", default="postgres")


class JwtConfig(BaseModel):
    secret: str = Field(alias="JWT_SECRET", default="secret")
    algorithm: str = Field(alias="JWT_ALGORITHM", default="HS256")


class S3Config(BaseModel):
    endpoint_url: str = Field(alias="S3_ENDPOINT_URL", default="http://localhost:9000")
    access_key: str = Field(alias="S3_ACCESS_KEY", default="minioadmin")
    secret_key: str = Field(alias="S3_SECRET_KEY", default="minioadmin")
    bucket_name: str = Field(alias="S3_BUCKET_NAME", default="match")


class SessionConfig(BaseModel):
    secret_key: str = Field(alias="SESSION_SECRET_KEY", default="changeme")


class HostsConfig(BaseModel):
    frontend_url: str = Field(alias="FRONTEND_URL", default="http://localhost:3000")
    backend_url: str = Field(alias="BACKEND_URL", default="http://localhost:8000")


class TelegramConfig(BaseModel):
    token: str = Field(alias="TELEGRAM_TOKEN", default="secret")
    chat_id: str = Field(alias="TELEGRAM_CHAT_ID", default="-421897791")


class KafkaConfig(BaseModel):
    host: str = Field(alias="KAFKA_HOST", default="localhost")
    port: str = Field(alias="KAFKA_PORT", default="9092")
    password: str = Field(alias="KAFKA_PASSWORD", default="")
    username: str = Field(alias="KAFKA_USERNAME", default="")


class MlServiceConfig(BaseModel):
    url: str = Field(alias="ML_SERVICE_URL", default="http://ml-service:8000")


class Config(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    postgres: PostgresConfig = Field(default_factory=lambda: PostgresConfig(**env))
    jwt: JwtConfig = Field(default_factory=lambda: JwtConfig(**env))
    s3: S3Config = Field(default_factory=lambda: S3Config(**env))
    oauth: OAuth = Field(default_factory=lambda: OAUTH)
    session: SessionConfig = Field(default_factory=lambda: SessionConfig(**env))
    hosts: HostsConfig = Field(default_factory=lambda: HostsConfig(**env))
    telegram: TelegramConfig = Field(default_factory=lambda: TelegramConfig(**env))
    kafka: KafkaConfig = Field(default_factory=lambda: KafkaConfig(**env))
    ml_service: MlServiceConfig = Field(default_factory=lambda: MlServiceConfig(**env))
