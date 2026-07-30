import logging
from contextlib import asynccontextmanager

from eventing.producer import EventProducer
from fastapi import FastAPI

from .api.routes import router
from .config import settings
from .db import Base, engine

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)

    producer = EventProducer(settings.kafka_bootstrap_servers)
    await producer.start()
    app.state.producer = producer

    yield

    await producer.stop()


app = FastAPI(title="Automation Service", lifespan=lifespan)
app.include_router(router)
