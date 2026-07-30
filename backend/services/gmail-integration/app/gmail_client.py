from __future__ import annotations

import uuid
from abc import ABC, abstractmethod


class GmailClient(ABC):
    @abstractmethod
    def exchange_oauth_code(self, account_email: str) -> tuple[str, str]: ...

    @abstractmethod
    def send_email(self, to_address: str, subject: str, content: str) -> str: ...


class MockGmailClient(GmailClient):
    def exchange_oauth_code(self, account_email: str) -> tuple[str, str]:
        return f"mock-access-{uuid.uuid4()}", f"mock-refresh-{uuid.uuid4()}"

    def send_email(self, to_address: str, subject: str, content: str) -> str:
        if "FORCE_FAIL" in (subject or "") or "FORCE_FAIL" in (content or ""):
            raise RuntimeError(f"mock Gmail API rejected send to {to_address}")
        return f"mock-message-{uuid.uuid4()}"


def get_gmail_client() -> GmailClient:
    return MockGmailClient()
