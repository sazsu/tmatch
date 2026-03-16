from os import environ as env

from pydantic import BaseModel, Field


class KafkaConfig(BaseModel):
    host: str = Field(alias="KAFKA_HOST", default="localhost")
    port: str = Field(alias="KAFKA_PORT", default="9092")
    password: str = Field(alias="KAFKA_PASSWORD", default="admin")
    username: str = Field(alias="KAFKA_USERNAME", default="admin")


class RedisConfig(BaseModel):
    host: str = Field(alias="REDIS_HOST", default="localhost")
    port: str = Field(alias="REDIS_PORT", default="6379")
    username: str = Field(alias="REDIS_USERNAME", default="")
    password: str = Field(alias="REDIS_PASSWORD", default="")


class QdrantConfig(BaseModel):
    host: str = Field(alias="QDRANT_HOST", default="localhost")
    port: str = Field(alias="QDRANT_PORT", default="6333")
    api_key: str = Field(alias="QDRANT_API_KEY", default="")


class Config(BaseModel):
    kafka: KafkaConfig = Field(default_factory=lambda: KafkaConfig(**env))
    redis: RedisConfig = Field(default_factory=lambda: RedisConfig(**env))
    qdrant: QdrantConfig = Field(default_factory=lambda: QdrantConfig(**env))
