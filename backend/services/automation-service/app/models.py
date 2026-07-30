from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


class AutomationSettings(Base):
    __tablename__ = "automation_settings"

    id: Mapped[str] = mapped_column(String, primary_key=True, default="default")
    auto_reply_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    approval_required: Mapped[bool] = mapped_column(Boolean, default=True)
    business_hours: Mapped[dict] = mapped_column(
        JSON, default=lambda: {"enabled": False, "start": "09:00", "end": "18:00"}
    )
    daily_limit: Mapped[int] = mapped_column(Integer, default=100)
    llm_provider: Mapped[str] = mapped_column(String, default="mock")
    prompt_templates: Mapped[dict] = mapped_column(JSON, default=dict)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )
