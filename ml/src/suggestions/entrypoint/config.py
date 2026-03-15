from os import environ as env

from pydantic import BaseModel, Field


class KafkaConfig(BaseModel):
    host: str = Field(alias="KAFKA_HOST", default="localhost")
    port: str = Field(alias="KAFKA_PORT", default="9092")
    password: str = Field(alias="KAFKA_PASSWORD", default="admin")
    username: str = Field(alias="KAFKA_USERNAME", default="admin")


class Config(BaseModel):
    kafka: KafkaConfig = Field(default_factory=lambda: KafkaConfig(**env))
