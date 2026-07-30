import logging

from eventing import Envelope
from eventing.schemas import EmailSendRequested

from .gmail_client import get_gmail_client

logger = logging.getLogger(__name__)

gmail_client = get_gmail_client()


async def handle_email_send_requested(topic: str, envelope: Envelope) -> None:
    event = EmailSendRequested.model_validate(envelope.payload)
    message_id = gmail_client.send_email(
        to_address=event.to_address,
        subject=event.subject,
        content=event.content,
    )
    logger.info(
        "sent email draft_id=%s conversation_id=%s provider_message_id=%s",
        event.draft_id,
        event.conversation_id,
        message_id,
    )
