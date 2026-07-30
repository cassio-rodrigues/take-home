from __future__ import annotations

import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class LLMClient(ABC):
    @abstractmethod
    def classify(self, subject: str, body: str, prompt_template: str | None = None) -> tuple[str, float]: ...


_KEYWORD_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("meeting_request", ("meeting", "schedule", "call", "calendar", "book a time")),
    ("not_interested", ("not interested", "unsubscribe", "stop emailing", "no thanks")),
    ("spam", ("viagra", "lottery", "click here now", "free money")),
    ("interested", ("interested", "sounds good", "yes please", "let's do it", "tell me more")),
]


class MockLLMClient(LLMClient):
    def classify(self, subject: str, body: str, prompt_template: str | None = None) -> tuple[str, float]:
        if prompt_template:
            logger.warning("MockLLMClient ignores prompt_template; classification always uses keyword rules")

        text = f"{subject or ''} {body or ''}"
        if "FORCE_FAIL" in text:
            raise RuntimeError("mock LLM provider error (forced for DLQ demo)")

        lowered = text.lower()
        for category, keywords in _KEYWORD_RULES:
            if any(keyword in lowered for keyword in keywords):
                return category, 0.9
        return "unclear", 0.4


def get_llm_client() -> LLMClient:
    return MockLLMClient()
