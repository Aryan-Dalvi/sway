from __future__ import annotations

import dataclasses

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from app.main import app
from app.security import RequestBodyLimitMiddleware
from app.settings import settings, validate_deployment_settings


def test_api_responses_carry_safe_browser_and_cache_headers() -> None:
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["referrer-policy"] == "no-referrer"
    assert response.headers["cache-control"] == "no-store"
    assert "camera=()" in response.headers["permissions-policy"]


def test_cors_allows_configured_local_origin_and_refuses_an_unknown_origin() -> None:
    preflight = {
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "X-Session-Token,Content-Type",
    }
    with TestClient(app) as client:
        allowed = client.options(
            "/agent/turn", headers={**preflight, "Origin": "http://localhost:5173"}
        )
        refused = client.options(
            "/agent/turn", headers={**preflight, "Origin": "https://attacker.example"}
        )
    assert allowed.status_code == 200
    assert allowed.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "access-control-allow-origin" not in refused.headers


def test_request_body_limit_rejects_before_the_endpoint_reads_the_body() -> None:
    limited = FastAPI()
    limited.add_middleware(RequestBodyLimitMiddleware, max_body_bytes=8)

    @limited.post("/")
    async def read_body(request: Request) -> dict[str, int]:
        return {"bytes": len(await request.body())}

    with TestClient(limited) as client:
        response = client.post("/", content=b"123456789")
    assert response.status_code == 413
    assert response.json()["detail"]["error"]["code"] == "TOO_LARGE"


def test_production_mode_rejects_demo_and_plain_http_settings() -> None:
    unsafe = dataclasses.replace(
        settings,
        deployment_env="production",
        demo_login_enabled=True,
        auto_seed_demo=True,
        api_docs_enabled=True,
        https_only=False,
        test_card_only=False,
        api_base_url="http://api.example",
        web_base_url="http://www.example",
        allowed_hosts=("*.example.com",),
        cors_origins=("https://www.example/private",),
    )
    with pytest.raises(RuntimeError, match="Unsafe production configuration") as caught:
        validate_deployment_settings(unsafe)
    message = str(caught.value)
    assert "DEMO_LOGIN_ENABLED" in message
    assert "AUTO_SEED_DEMO" in message
    assert "HTTPS_ONLY" in message
    assert "ALLOWED_HOSTS" in message
    assert "CORS_ORIGINS" in message


def test_production_mode_accepts_an_explicit_secure_configuration() -> None:
    secure = dataclasses.replace(
        settings,
        deployment_env="production",
        demo_login_enabled=False,
        auto_seed_demo=False,
        api_docs_enabled=False,
        https_only=True,
        test_card_only=True,
        api_base_url="https://api.sway.example",
        web_base_url="https://sway.example",
        allowed_hosts=("api.sway.example",),
        cors_origins=("https://sway.example", "https://merchant.example"),
        smtp_host=None,
    )
    validate_deployment_settings(secure)


@pytest.mark.parametrize(
    ("demo_mode", "api_key", "expected"),
    [(True, "sk-test", "demo"), (False, None, "demo"), (False, "sk-test", "live")],
)
def test_health_reports_whether_the_model_is_actually_reachable(
    monkeypatch: pytest.MonkeyPatch, demo_mode: bool, api_key: str | None, expected: str
) -> None:
    monkeypatch.setattr(
        "app.main.settings",
        dataclasses.replace(settings, demo_mode=demo_mode, openai_api_key=api_key),
    )
    with TestClient(app) as client:
        body = client.get("/health").json()
    assert body["ai_mode"] == expected
    assert "sk-test" not in str(body)
