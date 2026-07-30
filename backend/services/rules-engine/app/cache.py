from eventing.schemas import SettingsUpdated

from .decision import DEFAULT_RULES

_rules: dict = dict(DEFAULT_RULES)


def update_from_settings(event: SettingsUpdated) -> None:
    if event.scope == "automation":
        _rules.update(event.settings)


def get_rules() -> dict:
    return dict(_rules)
