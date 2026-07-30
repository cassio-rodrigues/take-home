from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class EmailReceived(BaseModel):
    email_id: str
    account_email: str
    from_address: str
    subject: str
    body: str
    thread_id: str
    received_at: datetime


class ClassificationCompleted(BaseModel):
    email_id: str
    thread_id: str
    account_email: str
    category: str
    confidence: float
    from_address: str
    subject: str
    body: str


class ConversationUpdated(BaseModel):
    conversation_id: str
    account_email: str
    from_address: str
    subject: str
    last_email_body: str
    category: str | None = None
    draft_id: str | None = None
    draft_content: str | None = None
    status: str


class DraftRequested(BaseModel):
    conversation_id: str
    account_email: str
    from_address: str
    subject: str
    email_body: str
    category: str
    auto_send: bool = False
    default_template: bool = False


class DraftGenerated(BaseModel):
    draft_id: str
    conversation_id: str
    account_email: str
    content: str
    auto_send: bool = False


class DraftUpdated(BaseModel):
    draft_id: str
    conversation_id: str
    account_email: str
    content: str


class SettingsUpdated(BaseModel):
    scope: str
    settings: dict


class EmailSendRequested(BaseModel):
    draft_id: str
    conversation_id: str
    account_email: str
    to_address: str
    subject: str
    content: str


class FailedEvent(BaseModel):
    original_topic: str
    original_payload: dict
    error: str
    service: str
