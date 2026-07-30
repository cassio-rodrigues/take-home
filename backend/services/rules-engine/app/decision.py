from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time, timezone

DEFAULT_RULES: dict = {
    "auto_reply_enabled": True,
    "approval_required": True,
    "business_hours": {"enabled": False, "start": "09:00", "end": "18:00"},
    "daily_limit": 100,
}


@dataclass(frozen=True)
class Decision:
    action: str
    auto_send: bool = False
    default_template: bool = False


def _within_business_hours(rules: dict, now: datetime | None = None) -> bool:
    business_hours = rules.get("business_hours", {})
    if not business_hours.get("enabled"):
        return True
    now = now or datetime.now(timezone.utc)
    start = time.fromisoformat(business_hours.get("start", "00:00"))
    end = time.fromisoformat(business_hours.get("end", "23:59"))
    return start <= now.time() <= end


def decide(category: str, rules: dict, now: datetime | None = None) -> Decision:
    rules = {**DEFAULT_RULES, **rules}

    if not rules.get("auto_reply_enabled", True):
        return Decision(action="ignore")

    if category == "spam":
        return Decision(action="ignore")

    if category == "not_interested":
        return Decision(action="draft", auto_send=True, default_template=True)

    if category in ("interested", "meeting_request", "unclear"):
        can_auto_send = (not rules.get("approval_required", True)) and _within_business_hours(rules, now)
        return Decision(action="draft", auto_send=can_auto_send)

    return Decision(action="ignore")
