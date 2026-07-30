from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from ..db import get_session
from ..models import Conversation

router = APIRouter()


def _serialize(c: Conversation) -> dict:
    return {
        "conversation_id": c.id,
        "account_email": c.account_email,
        "from_address": c.from_address,
        "subject": c.subject,
        "last_email_body": c.last_email_body,
        "category": c.category,
        "confidence": c.confidence,
        "draft_id": c.draft_id,
        "draft_content": c.draft_content,
        "status": c.status,
        "updated_at": c.updated_at.isoformat() if c.updated_at else None,
    }


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/conversations")
def list_conversations() -> list[dict]:
    with get_session() as session:
        conversations = session.scalars(select(Conversation).order_by(Conversation.updated_at.desc())).all()
        return [_serialize(c) for c in conversations]


@router.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: str) -> dict:
    with get_session() as session:
        conversation = session.get(Conversation, conversation_id)
        if conversation is None:
            raise HTTPException(status_code=404, detail="conversation not found")
        return _serialize(conversation)
