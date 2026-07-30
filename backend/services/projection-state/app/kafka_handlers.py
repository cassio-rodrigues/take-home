import logging

from eventing import Envelope, Topic
from eventing.schemas import ClassificationCompleted, ConversationUpdated, DraftGenerated, DraftUpdated
from sqlalchemy import select

from .db import get_session
from .models import Conversation

logger = logging.getLogger(__name__)


async def _publish_conversation_updated(producer, conversation: Conversation) -> None:
    event = ConversationUpdated(
        conversation_id=conversation.id,
        account_email=conversation.account_email,
        from_address=conversation.from_address,
        subject=conversation.subject,
        last_email_body=conversation.last_email_body,
        category=conversation.category,
        draft_id=conversation.draft_id,
        draft_content=conversation.draft_content,
        status=conversation.status,
    )
    await producer.publish(
        Topic.CONVERSATION_UPDATED, event_type="conversation.updated", payload=event, key=conversation.id
    )


async def handle_classification_completed(topic: str, envelope: Envelope, producer) -> None:
    event = ClassificationCompleted.model_validate(envelope.payload)
    with get_session() as session:
        conversation = session.get(Conversation, event.thread_id)
        if conversation is None:
            conversation = Conversation(id=event.thread_id)
            session.add(conversation)
        conversation.account_email = event.account_email
        conversation.from_address = event.from_address
        conversation.subject = event.subject
        conversation.last_email_body = event.body
        conversation.category = event.category
        conversation.confidence = event.confidence
        conversation.status = "classified"
        session.commit()
        session.refresh(conversation)
        await _publish_conversation_updated(producer, conversation)
    logger.info("conversation classified id=%s category=%s", event.thread_id, event.category)


async def handle_draft_generated(topic: str, envelope: Envelope, producer) -> None:
    event = DraftGenerated.model_validate(envelope.payload)
    with get_session() as session:
        conversation = session.get(Conversation, event.conversation_id)
        if conversation is None:
            conversation = Conversation(id=event.conversation_id, account_email=event.account_email, from_address="", subject="")
            session.add(conversation)
        conversation.draft_id = event.draft_id
        conversation.draft_content = event.content
        conversation.status = "draft_ready"
        session.commit()
        session.refresh(conversation)
        await _publish_conversation_updated(producer, conversation)
    logger.info("draft generated conversation_id=%s draft_id=%s", event.conversation_id, event.draft_id)


async def handle_draft_updated(topic: str, envelope: Envelope, producer) -> None:
    event = DraftUpdated.model_validate(envelope.payload)
    with get_session() as session:
        conversation = session.get(Conversation, event.conversation_id)
        if conversation is None:
            logger.warning("draft.updated for unknown conversation_id=%s", event.conversation_id)
            return
        conversation.draft_id = event.draft_id
        conversation.draft_content = event.content
        session.commit()
        session.refresh(conversation)
        await _publish_conversation_updated(producer, conversation)
    logger.info("draft updated conversation_id=%s draft_id=%s", event.conversation_id, event.draft_id)
