from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

Payload = TypeVar("Payload", bound=BaseModel)


class Envelope(BaseModel, Generic[Payload]):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str
    occurred_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    source_topic: str | None = None
    payload: dict[str, Any]

    @classmethod
    def wrap(cls, event_type: str, payload: BaseModel) -> "Envelope":
        return cls(event_type=event_type, payload=payload.model_dump(mode="json"))
