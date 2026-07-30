import asyncio
import logging
from contextlib import asynccontextmanager

from eventing import Envelope, Topic
from eventing.consumer import run_consumer
from eventing.producer import EventProducer
from fastapi import FastAPI

from .config import settings
from .kafka_handlers import handle_conversation_updated, handle_settings_updated

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    producer = EventProducer(settings.kafka_bootstrap_servers)
    await producer.start()
    app.state.producer = producer

    async def dispatch(topic: str, envelope: Envelope) -> None:
        if topic == Topic.CONVERSATION_UPDATED:
            await handle_conversation_updated(topic, envelope, producer)
        elif topic == Topic.SETTINGS_UPDATED:
            handle_settings_updated(envelope)

    consumer_task = asyncio.create_task(
        run_consumer(
            settings.kafka_bootstrap_servers,
            topics=[Topic.CONVERSATION_UPDATED, Topic.SETTINGS_UPDATED],
            group_id=settings.service_name,
            handler=dispatch,
        )
    )

    yield

    consumer_task.cancel()
    await producer.stop()


app = FastAPI(title="Rules Engine Service", lifespan=lifespan)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
