import base64
import hashlib
import hmac
import json
import time
from unittest.mock import AsyncMock, patch

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.api.webhooks import router as webhooks_router
from app.auth.clerk import _verify_token


@pytest.fixture(scope="module")
def rsa_keys():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("utf-8")
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")
    return private_pem, public_pem


def _sign_svix(secret: str, msg_id: str, timestamp: int, body: str) -> str:
    raw_secret = secret.removeprefix("whsec_")
    secret_bytes = base64.b64decode(raw_secret)
    to_sign = f"{msg_id}.{timestamp}.{body}".encode("utf-8")
    digest = hmac.new(secret_bytes, to_sign, hashlib.sha256).digest()
    return f"v1,{base64.b64encode(digest).decode('utf-8')}"


def test_verify_token_valid_and_azp_enforced(monkeypatch, rsa_keys):
    private_pem, public_pem = rsa_keys
    monkeypatch.setenv("CLERK_JWT_KEY", public_pem)
    monkeypatch.setenv("CLERK_ISSUER", "https://example.clerk.accounts.dev")
    monkeypatch.setenv("CLERK_AUTHORIZED_PARTIES", "http://localhost:3000")

    now = int(time.time())
    token = jwt.encode(
        {
            "sub": "user_123",
            "iss": "https://example.clerk.accounts.dev",
            "azp": "http://localhost:3000",
            "iat": now,
            "nbf": now,
            "exp": now + 300,
        },
        private_pem,
        algorithm="RS256",
    )
    claims = _verify_token(token)
    assert claims["sub"] == "user_123"
    assert claims["azp"] == "http://localhost:3000"


def test_verify_token_rejects_missing_azp_when_configured(monkeypatch, rsa_keys):
    private_pem, public_pem = rsa_keys
    monkeypatch.setenv("CLERK_JWT_KEY", public_pem)
    monkeypatch.setenv("CLERK_ISSUER", "https://example.clerk.accounts.dev")
    monkeypatch.setenv("CLERK_AUTHORIZED_PARTIES", "http://localhost:3000")

    now = int(time.time())
    token = jwt.encode(
        {
            "sub": "user_123",
            "iss": "https://example.clerk.accounts.dev",
            "exp": now + 300,
        },
        private_pem,
        algorithm="RS256",
    )
    with pytest.raises(HTTPException) as exc:
        _verify_token(token)
    assert exc.value.status_code == 401
    assert "unauthorized party" in exc.value.detail.lower()


def test_verify_token_rejects_wrong_azp(monkeypatch, rsa_keys):
    private_pem, public_pem = rsa_keys
    monkeypatch.setenv("CLERK_JWT_KEY", public_pem)
    monkeypatch.setenv("CLERK_ISSUER", "https://example.clerk.accounts.dev")
    monkeypatch.setenv("CLERK_AUTHORIZED_PARTIES", "http://localhost:3000")

    now = int(time.time())
    token = jwt.encode(
        {
            "sub": "user_123",
            "iss": "https://example.clerk.accounts.dev",
            "azp": "https://evil.example.com",
            "exp": now + 300,
        },
        private_pem,
        algorithm="RS256",
    )
    with pytest.raises(HTTPException) as exc:
        _verify_token(token)
    assert exc.value.status_code == 401


def test_verify_token_skips_azp_when_unset(monkeypatch, rsa_keys):
    private_pem, public_pem = rsa_keys
    monkeypatch.setenv("CLERK_JWT_KEY", public_pem)
    monkeypatch.setenv("CLERK_ISSUER", "https://example.clerk.accounts.dev")
    monkeypatch.setenv("CLERK_AUTHORIZED_PARTIES", "")

    now = int(time.time())
    token = jwt.encode(
        {
            "sub": "user_123",
            "iss": "https://example.clerk.accounts.dev",
            "exp": now + 300,
        },
        private_pem,
        algorithm="RS256",
    )
    claims = _verify_token(token)
    assert claims["sub"] == "user_123"


def test_verify_token_expired_and_nbf_leeway(monkeypatch, rsa_keys):
    private_pem, public_pem = rsa_keys
    monkeypatch.setenv("CLERK_JWT_KEY", public_pem)
    monkeypatch.setenv("CLERK_ISSUER", "https://example.clerk.accounts.dev")
    monkeypatch.setenv("CLERK_AUTHORIZED_PARTIES", "")

    now = int(time.time())
    expired = jwt.encode(
        {"sub": "user_123", "iss": "https://example.clerk.accounts.dev", "exp": now - 60},
        private_pem,
        algorithm="RS256",
    )
    with pytest.raises(HTTPException) as exc:
        _verify_token(expired)
    assert exc.value.status_code == 401

    future_nbf = jwt.encode(
        {
            "sub": "user_123",
            "iss": "https://example.clerk.accounts.dev",
            "nbf": now + 60,
            "exp": now + 300,
        },
        private_pem,
        algorithm="RS256",
    )
    with pytest.raises(HTTPException) as exc2:
        _verify_token(future_nbf)
    assert exc2.value.status_code == 401

    within_leeway_nbf = jwt.encode(
        {
            "sub": "user_123",
            "iss": "https://example.clerk.accounts.dev",
            "nbf": now + 5,
            "exp": now + 300,
        },
        private_pem,
        algorithm="RS256",
    )
    assert _verify_token(within_leeway_nbf)["sub"] == "user_123"


def test_clerk_webhook_dynamic_secret_and_replay_protection(monkeypatch):
    app = FastAPI()
    app.include_router(webhooks_router)
    client = TestClient(app)

    secret = "whsec_" + base64.b64encode(b"test-webhook-secret-key-123456").decode("utf-8")
    monkeypatch.setenv("CLERK_WEBHOOK_SECRET", secret)

    payload = json.dumps(
        {
            "type": "user.created",
            "data": {
                "id": "user_abc",
                "primary_email_address_id": "idn_1",
                "email_addresses": [{"id": "idn_1", "email_address": "a@example.com"}],
                "username": "alice",
            },
        }
    )
    now = int(time.time())
    msg_id = "msg_test_1"
    sig = _sign_svix(secret, msg_id, now, payload)

    with patch("app.api.webhooks.get_or_create_user", new_callable=AsyncMock) as mock_upsert:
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
    mock_upsert.assert_awaited_once_with(
        clerk_id="user_abc",
        email="a@example.com",
        username="alice",
    )

    # Replay with timestamp older than 5 minutes must be rejected
    old_ts = now - 600
    old_sig = _sign_svix(secret, msg_id, old_ts, payload)
    resp_old = client.post(
        "/webhooks/clerk",
        content=payload,
        headers={
            "svix-id": msg_id,
            "svix-timestamp": str(old_ts),
            "svix-signature": old_sig,
        },
    )
    assert resp_old.status_code == 401

    # Missing secret returns 500
    monkeypatch.setenv("CLERK_WEBHOOK_SECRET", "")
    resp_no_secret = client.post("/webhooks/clerk", content=payload)
    assert resp_no_secret.status_code == 500
