import asyncio
import logging
from contextlib import asynccontextmanager
from functools import partial

from eventing import Envelope, Topic
from eventing.consumer import run_consumer
from eventing.producer import EventProducer
from fastapi import FastAPI

from .api.routes import router
from .config import settings
from .db import Base, engine
from .kafka_handlers import handle_classification_completed, handle_draft_generated, handle_draft_updated

logging.basicConfig(level=logging.INFO)

_HANDLERS = {
    Topic.CLASSIFICATION_COMPLETED: handle_classification_completed,
    Topic.DRAFT_GENERATED: handle_draft_generated,
    Topic.DRAFT_UPDATED: handle_draft_updated,
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)

    producer = EventProducer(settings.kafka_bootstrap_servers)
    await producer.start()
    app.state.producer = producer

    async def dispatch(topic: str, envelope: Envelope) -> None:
        handler = _HANDLERS.get(topic)
        if handler:
            await handler(topic, envelope, producer)

    consumer_task = asyncio.create_task(
        run_consumer(
            settings.kafka_bootstrap_servers,
            topics=list(_HANDLERS.keys()),
            group_id=settings.service_name,
            handler=dispatch,
        )
    )

    yield

    consumer_task.cancel()
    await producer.stop()


app = FastAPI(title="Projection State Service", lifespan=lifespan)
app.include_router(router)
