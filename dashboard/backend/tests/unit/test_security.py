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
