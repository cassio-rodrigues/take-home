from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request
from sqlalchemy import select

from ..db import get_session
from ..models import DeadLetter

router = APIRouter()


def _serialize(d: DeadLetter) -> dict:
    return {
        "id": d.id,
        "service": d.service,
        "dlq_topic": d.dlq_topic,
        "original_topic": d.original_topic,
        "error": d.error,
        "status": d.status,
        "created_at": d.created_at.isoformat() if d.created_at else None,
        "retried_at": d.retried_at.isoformat() if d.retried_at else None,
    }


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/dead-letters")
def list_dead_letters() -> list[dict]:
    with get_session() as session:
        rows = session.scalars(select(DeadLetter).order_by(DeadLetter.created_at.desc())).all()
        return [_serialize(r) for r in rows]


@router.get("/dead-letters/{dead_letter_id}")
def get_dead_letter(dead_letter_id: str) -> dict:
    with get_session() as session:
        row = session.get(DeadLetter, dead_letter_id)
        if row is None:
            raise HTTPException(status_code=404, detail="dead letter not found")
        result = _serialize(row)
        result["original_envelope"] = row.original_envelope
        return result


@router.post("/dead-letters/{dead_letter_id}/retry")
async def retry_dead_letter(dead_letter_id: str, request: Request) -> dict:
    with get_session() as session:
        row = session.get(DeadLetter, dead_letter_id)
        if row is None:
            raise HTTPException(status_code=404, detail="dead letter not found")

        await request.app.state.producer.publish_raw(row.original_topic, row.original_envelope)

        row.status = "retried"
        row.retried_at = datetime.now(timezone.utc)
        session.commit()
        session.refresh(row)
        return _serialize(row)
