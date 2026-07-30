import logging

from eventing import Envelope, Topic
from eventing.schemas import ClassificationCompleted, EmailReceived, SettingsUpdated

from . import cache
from .llm_client import get_llm_client

logger = logging.getLogger(__name__)

llm_client = get_llm_client()


async def classify_and_publish(topic: str, envelope: Envelope, producer) -> None:
    event = EmailReceived.model_validate(envelope.payload)
    category, confidence = llm_client.classify(
        subject=event.subject, body=event.body, prompt_template=cache.get_prompt_template()
    )
    result = ClassificationCompleted(
        email_id=event.email_id,
        thread_id=event.thread_id,
        account_email=event.account_email,
        category=category,
        confidence=confidence,
        from_address=event.from_address,
        subject=event.subject,
        body=event.body,
    )
    await producer.publish(
        Topic.CLASSIFICATION_COMPLETED,
        event_type="classification.completed",
        payload=result,
        key=event.thread_id,
    )
    logger.info("classified email_id=%s category=%s confidence=%.2f", event.email_id, category, confidence)


def handle_settings_updated(envelope: Envelope) -> None:
    event = SettingsUpdated.model_validate(envelope.payload)
    cache.update_from_settings(event)
    logger.info("refreshed cache scope=%s", event.scope)
