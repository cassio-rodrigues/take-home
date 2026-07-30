import asyncio
import logging
from contextlib import asynccontextmanager

from eventing.consumer import run_consumer
from eventing.producer import EventProducer
from eventing.topics import DLQ_TOPICS
from fastapi import FastAPI

from .api.routes import router
from .config import settings
from .db import Base, engine
from .kafka_handlers import handle_dead_letter

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)

    producer = EventProducer(settings.kafka_bootstrap_servers)
    await producer.start()
    app.state.producer = producer

    consumer_task = asyncio.create_task(
        run_consumer(
            settings.kafka_bootstrap_servers,
            topics=list(DLQ_TOPICS),
            group_id=settings.service_name,
            handler=handle_dead_letter,
        )
    )

    yield

    consumer_task.cancel()
    await producer.stop()


app = FastAPI(title="Failure Management Service", lifespan=lifespan)
app.include_router(router)
