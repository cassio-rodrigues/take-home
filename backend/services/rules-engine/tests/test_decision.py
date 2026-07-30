from datetime import datetime, timezone

from app.decision import DEFAULT_RULES, decide


def test_spam_is_always_ignored():
    decision = decide("spam", DEFAULT_RULES)
    assert decision.action == "ignore"


def test_auto_reply_disabled_ignores_everything():
    rules = {**DEFAULT_RULES, "auto_reply_enabled": False}
    decision = decide("interested", rules)
    assert decision.action == "ignore"


def test_not_interested_gets_default_template_and_auto_sends():
    decision = decide("not_interested", DEFAULT_RULES)
    assert decision.action == "draft"
    assert decision.default_template is True
    assert decision.auto_send is True


def test_interested_requires_approval_by_default():
    decision = decide("interested", DEFAULT_RULES)
    assert decision.action == "draft"
    assert decision.auto_send is False


def test_interested_auto_sends_when_approval_not_required():
    rules = {**DEFAULT_RULES, "approval_required": False}
    decision = decide("interested", rules)
    assert decision.action == "draft"
    assert decision.auto_send is True


def test_meeting_request_and_unclear_also_go_to_draft():
    assert decide("meeting_request", DEFAULT_RULES).action == "draft"
    assert decide("unclear", DEFAULT_RULES).action == "draft"


def test_business_hours_block_auto_send_outside_window():
    rules = {
        **DEFAULT_RULES,
        "approval_required": False,
        "business_hours": {"enabled": True, "start": "09:00", "end": "18:00"},
    }
    outside_window = datetime(2026, 1, 1, 22, 0, tzinfo=timezone.utc)
    decision = decide("interested", rules, now=outside_window)
    assert decision.action == "draft"
    assert decision.auto_send is False


def test_business_hours_allow_auto_send_inside_window():
    rules = {
        **DEFAULT_RULES,
        "approval_required": False,
        "business_hours": {"enabled": True, "start": "09:00", "end": "18:00"},
    }
    inside_window = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
    decision = decide("interested", rules, now=inside_window)
    assert decision.auto_send is True
