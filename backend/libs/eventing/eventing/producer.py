from __future__ import annotations

import json
import logging

from aiokafka import AIOKafkaProducer
from pydantic import BaseModel

from .envelope import Envelope

logger = logging.getLogger(__name__)


class EventProducer:
    def __init__(self, bootstrap_servers: str) -> None:
        self._bootstrap_servers = bootstrap_servers
        self._producer: AIOKafkaProducer | None = None

    async def start(self) -> None:
        self._producer = AIOKafkaProducer(
            bootstrap_servers=self._bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
        )
        await self._producer.start()

    async def stop(self) -> None:
        if self._producer is not None:
            await self._producer.stop()

    async def publish(self, topic: str, event_type: str, payload: BaseModel, key: str | None = None) -> None:
        if self._producer is None:
            raise RuntimeError("EventProducer not started")
        envelope = Envelope.wrap(event_type=event_type, payload=payload)
        logger.info("publishing event_type=%s topic=%s event_id=%s", event_type, topic, envelope.event_id)
        await self._producer.send_and_wait(
            topic, value=envelope.model_dump(mode="json"), key=key.encode("utf-8") if key else None
        )

    async def publish_raw(self, topic: str, envelope_dict: dict, key: str | None = None) -> None:
        if self._producer is None:
            raise RuntimeError("EventProducer not started")
        logger.info("republishing event_id=%s to topic=%s", envelope_dict.get("event_id"), topic)
        await self._producer.send_and_wait(
            topic, value=envelope_dict, key=key.encode("utf-8") if key else None
        )
