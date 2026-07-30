from enum import StrEnum


class Topic(StrEnum):
    EMAIL_RECEIVED = "email.received"
    CLASSIFICATION_COMPLETED = "classification.completed"
    CLASSIFICATION_FAIL_DLQ = "classification.fail.dlq"
    GMAIL_FAIL_DLQ = "gmail.fail.dlq"
    CONVERSATION_UPDATED = "conversation.updated"
    DRAFT_REQUESTED = "draft.requested"
    DRAFT_GENERATED = "draft.generated"
    DRAFT_UPDATED = "draft.updated"
    DRAFT_FAIL_DLQ = "draft.fail.dlq"
    SETTINGS_UPDATED = "settings.updated"
    EMAIL_SEND_REQUESTED = "email.send.requested"


DLQ_TOPICS = (
    Topic.CLASSIFICATION_FAIL_DLQ,
    Topic.GMAIL_FAIL_DLQ,
    Topic.DRAFT_FAIL_DLQ,
)
