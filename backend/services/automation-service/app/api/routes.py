from eventing import Topic
from eventing.schemas import SettingsUpdated
from fastapi import APIRouter, Request
from pydantic import BaseModel

from ..db import get_session
from ..models import AutomationSettings

router = APIRouter()

SETTINGS_ID = "default"


def _get_or_create(session) -> AutomationSettings:
    settings_row = session.get(AutomationSettings, SETTINGS_ID)
    if settings_row is None:
        settings_row = AutomationSettings(id=SETTINGS_ID)
        session.add(settings_row)
        session.commit()
        session.refresh(settings_row)
    return settings_row


def _serialize(s: AutomationSettings) -> dict:
    return {
        "auto_reply_enabled": s.auto_reply_enabled,
        "approval_required": s.approval_required,
        "business_hours": s.business_hours,
        "daily_limit": s.daily_limit,
        "llm_provider": s.llm_provider,
        "prompt_templates": s.prompt_templates,
        "updated_at": s.updated_at.isoformat() if s.updated_at else None,
    }


class UpdateSettingsRequest(BaseModel):
    auto_reply_enabled: bool | None = None
    approval_required: bool | None = None
    business_hours: dict | None = None
    daily_limit: int | None = None
    llm_provider: str | None = None
    prompt_templates: dict | None = None


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/settings")
def get_settings() -> dict:
    with get_session() as session:
        return _serialize(_get_or_create(session))


@router.put("/settings")
async def update_settings(payload: UpdateSettingsRequest, request: Request) -> dict:
    with get_session() as session:
        settings_row = _get_or_create(session)
        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(settings_row, field, value)
        session.commit()
        session.refresh(settings_row)
        serialized = _serialize(settings_row)

    producer = request.app.state.producer
    automation_event = SettingsUpdated(
        scope="automation",
        settings={
            "auto_reply_enabled": serialized["auto_reply_enabled"],
            "approval_required": serialized["approval_required"],
            "business_hours": serialized["business_hours"],
            "daily_limit": serialized["daily_limit"],
        },
    )
    await producer.publish(Topic.SETTINGS_UPDATED, event_type="settings.updated", payload=automation_event)

    prompt_templates_event = SettingsUpdated(scope="prompt_templates", settings=serialized["prompt_templates"])
    await producer.publish(Topic.SETTINGS_UPDATED, event_type="settings.updated", payload=prompt_templates_event)

    return serialized
