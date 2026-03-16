from dishka.integrations.faststream import setup_dishka
from faststream import FastStream
from faststream.kafka import KafkaBroker
from faststream.security import SASLScram512

from suggestions.entrypoint.config import Config
from suggestions.entrypoint.ioc.build_kafka_container import build_faststream_container
from suggestions.presentation.kafka import setup_kafka_routers

config = Config()


def get_faststream_app() -> FastStream:
    security = SASLScram512(username=config.kafka.username, password=config.kafka.password)
    broker = KafkaBroker(f"{config.kafka.host}:{config.kafka.port}", security=security)
    setup_kafka_routers(broker=broker)

    faststream_app = FastStream(broker)

    container = build_faststream_container(config)
    setup_dishka(app=faststream_app, container=container)

    return faststream_app
