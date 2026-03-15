from faststream import FastStream
from faststream.kafka import KafkaBroker
from faststream.security import SASLScram512

from suggestions.entrypoint.config import Config
from suggestions.presentation.kafka import setup_kafka_routers

config = Config()


def get_faststream_app() -> FastStream:
    security = SASLScram512(username=config.kafka.username, password=config.kafka.password)
    broker = KafkaBroker(f"{config.kafka.host}:{config.kafka.port}", security=security)
    setup_kafka_routers(broker=broker)

    return FastStream(broker)
