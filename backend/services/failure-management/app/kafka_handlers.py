import logging

from eventing import Envelope
from eventing.schemas import FailedEvent

from .db import get_session
from .models import DeadLetter

logger = logging.getLogger(__name__)


async def handle_dead_letter(topic: str, envelope: Envelope) -> None:
    event = FailedEvent.model_validate(envelope.payload)
    with get_session() as session:
        dead_letter = DeadLetter(
            service=event.service,
            dlq_topic=topic,
            original_topic=event.original_topic,
            original_envelope=event.original_payload,
            error=event.error,
        )
        session.add(dead_letter)
        session.commit()
    logger.warning(
        "dead letter recorded service=%s original_topic=%s error=%s", event.service, event.original_topic, event.error
    )
