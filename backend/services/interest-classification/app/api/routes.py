from eventing import Topic
from eventing.schemas import SettingsUpdated
from fastapi import APIRouter, Request
from pydantic import BaseModel

from .. import cache
from ..db import get_session
from ..models import PromptTemplate

router = APIRouter()

TEMPLATE_ID = "default"


def _get_or_create(session) -> PromptTemplate:
    row = session.get(PromptTemplate, TEMPLATE_ID)
    if row is None:
        row = PromptTemplate(id=TEMPLATE_ID)
        session.add(row)
        session.commit()
        session.refresh(row)
    return row


class UpdatePromptTemplateRequest(BaseModel):
    classification: str


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/prompt-template")
def get_prompt_template() -> dict:
    with get_session() as session:
        row = _get_or_create(session)
        return {"classification": row.classification, "updated_at": row.updated_at.isoformat()}


@router.put("/prompt-template")
async def update_prompt_template(payload: UpdatePromptTemplateRequest, request: Request) -> dict:
    with get_session() as session:
        row = _get_or_create(session)
        row.classification = payload.classification
        session.commit()
        session.refresh(row)
        serialized = {"classification": row.classification, "updated_at": row.updated_at.isoformat()}

    cache.update_from_settings(SettingsUpdated(scope="prompt_templates", settings={"classification": row.classification}))
    await request.app.state.producer.publish(
        Topic.SETTINGS_UPDATED,
        event_type="settings.updated",
        payload=SettingsUpdated(scope="prompt_templates", settings={"classification": row.classification}),
    )
    return serialized
