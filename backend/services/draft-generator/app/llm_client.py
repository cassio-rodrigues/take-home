from __future__ import annotations

from abc import ABC, abstractmethod

_DEFAULT_CLOSING_TEMPLATE = (
    "Hi,\n\nThanks so much for taking the time to reply — I appreciate you letting me know. "
    "I won't follow up further, but please don't hesitate to reach out if anything changes.\n\n"
    "Best regards"
)

_CATEGORY_OPENERS = {
    "interested": "Thanks for your interest! I'd love to share more details.",
    "meeting_request": "Great, I'd be happy to set up some time to talk.",
    "unclear": "Thanks for getting back to me — just want to make sure I understand correctly.",
}


class LLMClient(ABC):
    @abstractmethod
    def draft(self, subject: str, body: str, category: str, from_address: str) -> str: ...


class MockLLMClient(LLMClient):
    def draft(self, subject: str, body: str, category: str, from_address: str) -> str:
        if "FORCE_FAIL" in f"{subject or ''} {body or ''}":
            raise RuntimeError("mock LLM provider error (forced for DLQ demo)")

        opener = _CATEGORY_OPENERS.get(category, "Thanks for your email.")
        return (
            f"Hi,\n\n{opener}\n\n"
            f'In response to: "{(body or "").strip()[:200]}"\n\n'
            "Let me know if you have any questions.\n\nBest regards"
        )


def get_llm_client() -> LLMClient:
    return MockLLMClient()


def default_template_content() -> str:
    return _DEFAULT_CLOSING_TEMPLATE
