"""Tests for JWT secret enforcement and token operations."""

import os
from unittest.mock import patch

import pytest


def test_jwt_secret_too_short_raises():
    """JWT_SECRET_KEY < 32 chars must raise RuntimeError at import."""
    import importlib

    with patch.dict(os.environ, {"JWT_SECRET_KEY": "short"}, clear=False):
        with pytest.raises(RuntimeError, match="JWT_SECRET_KEY must be set"):
            import app.utils.security as sec

            importlib.reload(sec)


def test_jwt_secret_missing_raises():
    """Missing JWT_SECRET_KEY must raise RuntimeError."""
    import importlib

    env = os.environ.copy()
    env.pop("JWT_SECRET_KEY", None)
    with patch.dict(os.environ, env, clear=True):
        with pytest.raises(RuntimeError, match="JWT_SECRET_KEY must be set"):
            import app.utils.security as sec

            importlib.reload(sec)


def test_jwt_roundtrip():
    """Valid secret allows token creation and decoding."""
    from app.utils.security import create_access_token, decode_access_token

    token = create_access_token("user-1", "testuser")
    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == "user-1"
    assert payload["username"] == "testuser"


def test_create_refresh_token_returns_raw_and_hash():
    from app.utils.security import create_refresh_token

    raw, hashed = create_refresh_token()
    assert isinstance(raw, str)
    assert isinstance(hashed, str)
    assert len(raw) >= 32  # url-safe base64
    assert len(hashed) == 64  # SHA-256 hex digest
    assert raw != hashed


def test_hash_refresh_token_deterministic():
    from app.utils.security import create_refresh_token, hash_refresh_token

    raw, hashed = create_refresh_token()
    assert hash_refresh_token(raw) == hashed


def test_hash_refresh_token_different_inputs():
    from app.utils.security import hash_refresh_token

    h1 = hash_refresh_token("token-a")
    h2 = hash_refresh_token("token-b")
    assert h1 != h2


def test_refresh_token_expire_days():
    from app.utils.security import REFRESH_TOKEN_EXPIRE_DAYS

    assert REFRESH_TOKEN_EXPIRE_DAYS == 30
