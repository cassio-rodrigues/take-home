import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


class DeadLetter(Base):
    __tablename__ = "dead_letters"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    service: Mapped[str] = mapped_column(String)
    dlq_topic: Mapped[str] = mapped_column(String)
    original_topic: Mapped[str] = mapped_column(String)
    original_envelope: Mapped[dict] = mapped_column(JSON)
    error: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String, default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    retried_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
