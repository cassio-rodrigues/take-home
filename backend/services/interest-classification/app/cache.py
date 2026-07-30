from eventing.schemas import SettingsUpdated

_cache: dict[str, dict] = {}


def update_from_settings(event: SettingsUpdated) -> None:
    _cache[event.scope] = event.settings


def get_prompt_template() -> str | None:
    return _cache.get("prompt_templates", {}).get("classification")
