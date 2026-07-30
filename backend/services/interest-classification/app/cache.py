from eventing.schemas import SettingsUpdated

from .db import get_session
from .models import PromptTemplate

_cache: dict[str, dict] = {}


def seed_from_db() -> None:
    with get_session() as session:
        row = session.get(PromptTemplate, "default")
        if row is not None:
            _cache["prompt_templates"] = {"classification": row.classification}


def update_from_settings(event: SettingsUpdated) -> None:
    _cache[event.scope] = event.settings


def get_prompt_template() -> str | None:
    return _cache.get("prompt_templates", {}).get("classification")
