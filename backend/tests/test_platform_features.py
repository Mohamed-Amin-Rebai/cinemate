import base64
import hashlib
import hmac
import json
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.adk.rehydrate import rehydrate_session
from app.adk.session import session_service
from app.api.webhooks import router as webhooks_router
from app.auth.clerk import _verify_token
from app.main import _get_cors_origins, app as main_app
from app.middleware.rate_limit import rate_limit_dependency, rate_limiter
from app.services.movie_service import _is_cache_fresh


def _sign_svix(secret: str, msg_id: str, timestamp: int, body: str) -> str:
    raw_secret = secret.removeprefix("whsec_")
    secret_bytes = base64.b64decode(raw_secret)
    to_sign = f"{msg_id}.{timestamp}.{body}".encode("utf-8")
    digest = hmac.new(secret_bytes, to_sign, hashlib.sha256).digest()
    return f"v1,{base64.b64encode(digest).decode('utf-8')}"


def test_clerk_webhook_user_deleted(monkeypatch):
    app = FastAPI()
    app.include_router(webhooks_router)
    client = TestClient(app)

    secret = "whsec_" + base64.b64encode(b"test-webhook-secret-key-123456").decode("utf-8")
    monkeypatch.setenv("CLERK_WEBHOOK_SECRET", secret)

    payload = json.dumps(
        {
            "type": "user.deleted",
            "data": {"id": "user_del_1"},
        }
    )
    now = int(time.time())
    msg_id = "msg_del_1"
    sig = _sign_svix(secret, msg_id, now, payload)

    with patch("app.api.webhooks.delete_user_by_clerk_id", new_callable=AsyncMock, return_value=True) as mock_del:
        resp = client.post(
            "/webhooks/clerk",
            content=payload,
            headers={
                "svix-id": msg_id,
                "svix-timestamp": str(now),
                "svix-signature": sig,
            },
        )
    assert resp.status_code == 200
    assert resp.json() == {"received": True}
    mock_del.assert_awaited_once_with("user_del_1")


def test_health_and_ready_endpoints():
    client = TestClient(main_app, raise_server_exceptions=False)

    health_resp = client.get("/health")
    assert health_resp.status_code == 200
    assert health_resp.json() == {"status": "ok"}

    mock_db = MagicMock()
    mock_db.is_connected.return_value = True
    mock_db.user.find_first = AsyncMock(return_value=None)
    with patch("app.main.db", mock_db):
        ready_resp = client.get("/ready")
    assert ready_resp.status_code == 200
    assert ready_resp.json() == {"status": "ready"}

    mock_db.user.find_first = AsyncMock(side_effect=RuntimeError("db down"))
    with patch("app.main.db", mock_db):
        unavail_resp = client.get("/ready")
    assert unavail_resp.status_code == 503
    assert unavail_resp.json()["status"] == "unavailable"


def test_rate_limiter_enforces_limit(monkeypatch):
    rate_limiter.reset()
    monkeypatch.setenv("TEST_RATE_LIMIT", "2")

    app = FastAPI()
    dep = rate_limit_dependency("test_scope", "TEST_RATE_LIMIT", default_limit=10, window_seconds=60)

    @app.get("/limited", dependencies=[])
    async def limited_endpoint():
        return {"ok": True}

    from fastapi import Depends

    @app.get("/guarded", dependencies=[Depends(dep)])
    async def guarded_endpoint():
        return {"ok": True}

    client = TestClient(app)
    assert client.get("/guarded").status_code == 200
    assert client.get("/guarded").status_code == 200
    blocked = client.get("/guarded")
    assert blocked.status_code == 429
    assert "Retry-After" in blocked.headers
    rate_limiter.reset()


def test_cors_origins_env(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", "https://cinemate.app, https://www.cinemate.app/")
    assert _get_cors_origins() == ["https://cinemate.app", "https://www.cinemate.app"]

    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    assert _get_cors_origins() == ["http://localhost:3000"]


def test_movie_cache_ttl(monkeypatch):
    monkeypatch.setenv("MOVIE_CACHE_TTL_DAYS", "7")
    fresh = SimpleNamespace(cachedAt=datetime.now(timezone.utc) - timedelta(days=1))
    stale = SimpleNamespace(cachedAt=datetime.now(timezone.utc) - timedelta(days=8))
    assert _is_cache_fresh(fresh) is True
    assert _is_cache_fresh(stale) is False
    assert _is_cache_fresh(None) is False


def test_verify_token_requires_issuer_even_with_jwt_key(monkeypatch):
    monkeypatch.setenv("CLERK_JWT_KEY", "dummy-key")
    monkeypatch.setenv("CLERK_ISSUER", "")
    with pytest.raises(RuntimeError, match="CLERK_ISSUER"):
        _verify_token("dummy.jwt.token")


@pytest.mark.asyncio
async def test_rehydrate_session_caps_history():
    fake_history = [
        SimpleNamespace(role="user" if i % 2 == 0 else "assistant", content=f"msg-{i}")
        for i in range(60)
    ]
    with patch("app.adk.rehydrate.get_chat_history", new_callable=AsyncMock, return_value=fake_history):
        session = await rehydrate_session("conv_cap_test", "user_cap_test", limit=40)

    assert len(session.events) == 40
    assert session.events[0].content.parts[0].text == "msg-20"
    assert session.events[-1].content.parts[0].text == "msg-59"
    await session_service.delete_session(
        app_name="cinemate",
        user_id="user_cap_test",
        session_id="conv_cap_test",
    )
