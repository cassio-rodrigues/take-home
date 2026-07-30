import asyncio
import logging
from contextlib import asynccontextmanager
from functools import partial

from eventing import Topic
from eventing.consumer import run_consumer
from eventing.dlq import consume_with_dlq
from eventing.producer import EventProducer
from fastapi import FastAPI

from .api.routes import router
from .config import settings
from .db import Base, engine
from .kafka_handlers import handle_draft_requested

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)

    producer = EventProducer(settings.kafka_bootstrap_servers)
    await producer.start()
    app.state.producer = producer

    handler = consume_with_dlq(
        service_name=settings.service_name,
        producer=producer,
        dlq_topic=Topic.DRAFT_FAIL_DLQ,
        handler=partial(handle_draft_requested, producer=producer),
    )
    consumer_task = asyncio.create_task(
        run_consumer(
            settings.kafka_bootstrap_servers,
            topics=[Topic.DRAFT_REQUESTED],
            group_id=settings.service_name,
            handler=handler,
        )
    )

    yield

    consumer_task.cancel()
    await producer.stop()


app = FastAPI(title="Draft Generator Service", lifespan=lifespan)
app.include_router(router)
