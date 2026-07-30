import logging

from eventing import Envelope, Topic
from eventing.schemas import ConversationUpdated, DraftRequested, SettingsUpdated

from . import cache
from .decision import decide

logger = logging.getLogger(__name__)


async def handle_conversation_updated(topic: str, envelope: Envelope, producer) -> None:
    event = ConversationUpdated.model_validate(envelope.payload)
    if not event.category or event.status not in ("classified",):
        return

    decision = decide(event.category, cache.get_rules())
    logger.info("decision conversation_id=%s category=%s -> %s", event.conversation_id, event.category, decision)

    if decision.action != "draft":
        return

    draft_request = DraftRequested(
        conversation_id=event.conversation_id,
        account_email=event.account_email,
        from_address=event.from_address,
        subject=event.subject,
        email_body=event.last_email_body,
        category=event.category,
        auto_send=decision.auto_send,
        default_template=decision.default_template,
    )
    await producer.publish(
        Topic.DRAFT_REQUESTED, event_type="draft.requested", payload=draft_request, key=event.conversation_id
    )


def handle_settings_updated(envelope: Envelope) -> None:
    event = SettingsUpdated.model_validate(envelope.payload)
    cache.update_from_settings(event)
    logger.info("refreshed rules cache scope=%s", event.scope)
