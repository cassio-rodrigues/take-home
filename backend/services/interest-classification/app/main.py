import asyncio
import logging
from contextlib import asynccontextmanager
from functools import partial

from eventing import Envelope, Topic
from eventing.consumer import run_consumer
from eventing.dlq import consume_with_dlq
from eventing.producer import EventProducer
from fastapi import FastAPI

from . import cache
from .api.routes import router
from .config import settings
from .db import Base, engine
from .kafka_handlers import classify_and_publish, handle_settings_updated

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    cache.seed_from_db()

    producer = EventProducer(settings.kafka_bootstrap_servers)
    await producer.start()
    app.state.producer = producer

    classify_with_dlq = consume_with_dlq(
        service_name=settings.service_name,
        producer=producer,
        dlq_topic=Topic.CLASSIFICATION_FAIL_DLQ,
        handler=partial(classify_and_publish, producer=producer),
    )

    async def dispatch(topic: str, envelope: Envelope) -> None:
        if topic == Topic.EMAIL_RECEIVED:
            await classify_with_dlq(topic, envelope)
        elif topic == Topic.SETTINGS_UPDATED:
            handle_settings_updated(envelope)

    consumer_task = asyncio.create_task(
        run_consumer(
            settings.kafka_bootstrap_servers,
            topics=[Topic.EMAIL_RECEIVED, Topic.SETTINGS_UPDATED],
            group_id=settings.service_name,
            handler=dispatch,
        )
    )

    yield

    consumer_task.cancel()
    await producer.stop()


app = FastAPI(title="Interest Classification Service", lifespan=lifespan)
app.include_router(router)
