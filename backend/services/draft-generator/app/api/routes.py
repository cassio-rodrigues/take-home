from eventing import Topic
from eventing.schemas import DraftUpdated, EmailSendRequested
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from ..db import get_session
from ..models import Draft

router = APIRouter()


def _serialize(d: Draft) -> dict:
    return {
        "draft_id": d.id,
        "conversation_id": d.conversation_id,
        "account_email": d.account_email,
        "to_address": d.to_address,
        "subject": d.subject,
        "content": d.content,
        "category": d.category,
        "status": d.status,
        "updated_at": d.updated_at.isoformat() if d.updated_at else None,
    }


class EditDraftRequest(BaseModel):
    content: str


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/drafts/{draft_id}")
def get_draft(draft_id: str) -> dict:
    with get_session() as session:
        draft = session.get(Draft, draft_id)
        if draft is None:
            raise HTTPException(status_code=404, detail="draft not found")
        return _serialize(draft)


@router.patch("/drafts/{draft_id}")
async def edit_draft(draft_id: str, payload: EditDraftRequest, request: Request) -> dict:
    with get_session() as session:
        draft = session.get(Draft, draft_id)
        if draft is None:
            raise HTTPException(status_code=404, detail="draft not found")
        draft.content = payload.content
        draft.status = "edited"
        session.commit()
        session.refresh(draft)
        serialized = _serialize(draft)

    event = DraftUpdated(
        draft_id=draft.id,
        conversation_id=draft.conversation_id,
        account_email=draft.account_email,
        content=draft.content,
    )
    await request.app.state.producer.publish(
        Topic.DRAFT_UPDATED, event_type="draft.updated", payload=event, key=draft.conversation_id
    )
    return serialized


@router.post("/drafts/{draft_id}/send")
async def send_draft(draft_id: str, request: Request) -> dict:
    with get_session() as session:
        draft = session.get(Draft, draft_id)
        if draft is None:
            raise HTTPException(status_code=404, detail="draft not found")
        draft.status = "sent"
        session.commit()
        session.refresh(draft)
        serialized = _serialize(draft)

    event = EmailSendRequested(
        draft_id=draft.id,
        conversation_id=draft.conversation_id,
        account_email=draft.account_email,
        to_address=draft.to_address,
        subject=draft.subject,
        content=draft.content,
    )
    await request.app.state.producer.publish(
        Topic.EMAIL_SEND_REQUESTED, event_type="email.send.requested", payload=event, key=draft.conversation_id
    )
    return serialized
