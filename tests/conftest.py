"""Run the API suite with disposable storage and offline integrations."""

from __future__ import annotations

import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory

# Fixtures reset both databases. Set paths before importing app.settings, which reads
# the environment once. The seed and demo login also use the database's parent directory.
_storage = TemporaryDirectory(prefix="sway-pytest-")
_root = Path(_storage.name)
os.environ["DATABASE_PATH"] = str(_root / "sway.db")
os.environ["ISSUER_DATABASE_PATH"] = str(_root / "issuer.db")
os.environ["AGENT_PRIVATE_KEY_PATH"] = str(_root / "agent-ed25519.pem")
os.environ["RECEIPT_OUTBOX_PATH"] = str(_root / "outbox")
os.environ["SMTP_HOST"] = ""
os.environ["OPENAI_API_KEY"] = ""
os.environ["DEMO_MERCHANT_KEY"] = ""
os.environ["DEMO_CONSUMER_PASSWORD"] = "mysa-demo-password"
os.environ["DEMO_MERCHANT_ID"] = "m_mysa"
os.environ["TEST_CARD_ONLY"] = "1"
os.environ["HTTPS_ONLY"] = "0"
os.environ["DEMO_MODE"] = "1"
os.environ["PAYMENT_ADAPTER"] = "simulator"
os.environ["DEPLOYMENT_ENV"] = "test"
os.environ["API_DOCS_ENABLED"] = "1"
os.environ["AUTO_SEED_DEMO"] = "0"
os.environ["DEMO_LOGIN_ENABLED"] = "1"
os.environ["ALLOWED_HOSTS"] = "testserver,localhost,127.0.0.1"

import pytest
from fastapi.testclient import TestClient

from app.auth import clear_rate_limits


@pytest.fixture(autouse=True)
def _reset_rate_limits():
    """The throttle is process-global; tests share a process and would accumulate into it."""
    clear_rate_limits()
    yield
    clear_rate_limits()

_SESSION_PATH = re.compile(r"/agent/session/(?P<session_id>[^/?]+)")


class SessionAwareClient(TestClient):
    """A TestClient that holds each session's token, the way a browser does.

    Every session-scoped endpoint requires X-Session-Token. Rather than thread that header
    through every call in the suite, this learns the token minted by POST /agent/session and
    attaches the matching one per request - so tests exercise the real authenticated path
    without each assertion having to restate it. A test that wants to prove isolation still
    can: pass an explicit X-Session-Token and it wins over the remembered one.
    """

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.session_tokens: dict[str, str] = {}
        self.consumer_token: str | None = None

    @staticmethod
    def _session_id_for(url: str, kwargs: dict) -> str | None:
        body = kwargs.get("json")
        if isinstance(body, dict) and isinstance(body.get("session_id"), str):
            return body["session_id"]
        params = kwargs.get("params")
        if isinstance(params, dict) and isinstance(params.get("session_id"), str):
            return params["session_id"]
        text = str(url)
        query = re.search(r"[?&]session_id=([^&]+)", text)
        if query:
            return query.group(1)
        path = _SESSION_PATH.search(text)
        return path.group("session_id") if path else None

    def request(self, method: str, url, **kwargs):  # type: ignore[override]
        headers = dict(kwargs.get("headers") or {})
        session_id = self._session_id_for(url, kwargs)
        if session_id and session_id in self.session_tokens:
            headers.setdefault("X-Session-Token", self.session_tokens[session_id])
        if self.consumer_token:
            headers.setdefault("Authorization", f"Bearer {self.consumer_token}")
        kwargs["headers"] = headers

        response = super().request(method, url, **kwargs)

        if str(url).endswith("/agent/session") and response.status_code == 200:
            payload = response.json()
            if "session_token" in payload:
                self.session_tokens[payload["session_id"]] = payload["session_token"]
        return response
