from __future__ import annotations

import json
import logging
from typing import Awaitable, Callable, Iterable

from aiokafka import AIOKafkaConsumer

from .envelope import Envelope

logger = logging.getLogger(__name__)

Handler = Callable[[str, Envelope], Awaitable[None]]


async def run_consumer(
    bootstrap_servers: str,
    topics: Iterable[str],
    group_id: str,
    handler: Handler,
) -> None:
    consumer = AIOKafkaConsumer(
        *topics,
        bootstrap_servers=bootstrap_servers,
        group_id=group_id,
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        auto_offset_reset="earliest",
        enable_auto_commit=True,
    )
    await consumer.start()
    logger.info("consumer group=%s started for topics=%s", group_id, list(topics))
    try:
        async for record in consumer:
            envelope = Envelope.model_validate(record.value)
            try:
                await handler(record.topic, envelope)
            except Exception:
                logger.exception(
                    "unhandled error processing event_type=%s topic=%s event_id=%s",
                    envelope.event_type,
                    record.topic,
                    envelope.event_id,
                )
    finally:
        await consumer.stop()
