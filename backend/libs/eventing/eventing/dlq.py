from __future__ import annotations

import logging
from typing import Awaitable, Callable

from .envelope import Envelope
from .producer import EventProducer
from .schemas import FailedEvent

logger = logging.getLogger(__name__)

Handler = Callable[[str, Envelope], Awaitable[None]]


def consume_with_dlq(
    service_name: str,
    producer: EventProducer,
    dlq_topic: str,
    handler: Handler,
) -> Handler:
    async def wrapped(topic: str, envelope: Envelope) -> None:
        try:
            await handler(topic, envelope)
        except Exception as exc:
            logger.exception(
                "handler failed, sending to dlq=%s event_type=%s event_id=%s",
                dlq_topic,
                envelope.event_type,
                envelope.event_id,
            )
            failed = FailedEvent(
                original_topic=topic,
                original_payload=envelope.model_dump(mode="json"),
                error=str(exc),
                service=service_name,
            )
            await producer.publish(dlq_topic, event_type="event.failed", payload=failed)

    return wrapped
