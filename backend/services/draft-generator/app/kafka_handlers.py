import logging

from eventing import Envelope, Topic
from eventing.schemas import DraftGenerated, DraftRequested, EmailSendRequested

from .db import get_session
from .llm_client import default_template_content, get_llm_client
from .models import Draft

logger = logging.getLogger(__name__)

llm_client = get_llm_client()


def _reply_subject(subject: str) -> str:
    return subject if subject.lower().startswith("re:") else f"Re: {subject}"


async def handle_draft_requested(topic: str, envelope: Envelope, producer) -> None:
    event = DraftRequested.model_validate(envelope.payload)

    content = (
        default_template_content()
        if event.default_template
        else llm_client.draft(
            subject=event.subject, body=event.email_body, category=event.category, from_address=event.from_address
        )
    )

    with get_session() as session:
        draft = Draft(
            conversation_id=event.conversation_id,
            account_email=event.account_email,
            to_address=event.from_address,
            subject=_reply_subject(event.subject),
            content=content,
            category=event.category,
        )
        session.add(draft)
        session.commit()
        session.refresh(draft)

    generated = DraftGenerated(
        draft_id=draft.id,
        conversation_id=event.conversation_id,
        account_email=event.account_email,
        content=content,
        auto_send=event.auto_send,
    )
    await producer.publish(
        Topic.DRAFT_GENERATED, event_type="draft.generated", payload=generated, key=event.conversation_id
    )
    logger.info("draft generated draft_id=%s conversation_id=%s auto_send=%s", draft.id, event.conversation_id, event.auto_send)

    if event.auto_send:
        send_request = EmailSendRequested(
            draft_id=draft.id,
            conversation_id=event.conversation_id,
            account_email=event.account_email,
            to_address=draft.to_address,
            subject=draft.subject,
            content=content,
        )
        await producer.publish(
            Topic.EMAIL_SEND_REQUESTED,
            event_type="email.send.requested",
            payload=send_request,
            key=event.conversation_id,
        )
        with get_session() as session:
            db_draft = session.get(Draft, draft.id)
            db_draft.status = "sent"
            session.commit()
