import uuid
from datetime import datetime, timezone

from eventing import Topic
from eventing.schemas import EmailReceived
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import select

from ..db import get_session
from ..gmail_client import get_gmail_client
from ..models import AuthToken

router = APIRouter()
gmail_client = get_gmail_client()


class ConnectAccountRequest(BaseModel):
    account_email: str


class SimulateEmailRequest(BaseModel):
    account_email: str
    from_address: str
    subject: str
    body: str
    thread_id: str | None = None


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.post("/accounts/connect")
def connect_account(payload: ConnectAccountRequest) -> dict:
    access_token, refresh_token = gmail_client.exchange_oauth_code(payload.account_email)
    with get_session() as session:
        existing = session.scalar(select(AuthToken).where(AuthToken.account_email == payload.account_email))
        if existing:
            existing.access_token = access_token
            existing.refresh_token = refresh_token
            existing.status = "connected"
        else:
            existing = AuthToken(
                account_email=payload.account_email,
                access_token=access_token,
                refresh_token=refresh_token,
            )
            session.add(existing)
        session.commit()
        return {"account_email": existing.account_email, "status": existing.status}


@router.get("/accounts")
def list_accounts() -> list[dict]:
    with get_session() as session:
        accounts = session.scalars(select(AuthToken)).all()
        return [{"account_email": a.account_email, "status": a.status} for a in accounts]


@router.post("/webhook/gmail/simulate")
async def simulate_gmail_push(payload: SimulateEmailRequest, request: Request) -> dict:
    with get_session() as session:
        account = session.scalar(select(AuthToken).where(AuthToken.account_email == payload.account_email))
        if not account:
            raise HTTPException(status_code=404, detail="account not connected — call /accounts/connect first")

    event = EmailReceived(
        email_id=str(uuid.uuid4()),
        account_email=payload.account_email,
        from_address=payload.from_address,
        subject=payload.subject,
        body=payload.body,
        thread_id=payload.thread_id or str(uuid.uuid4()),
        received_at=datetime.now(timezone.utc),
    )
    await request.app.state.producer.publish(
        Topic.EMAIL_RECEIVED, event_type="email.received", payload=event, key=event.thread_id
    )
    return {"email_id": event.email_id, "thread_id": event.thread_id}
