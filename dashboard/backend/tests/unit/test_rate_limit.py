"""Tests for rate limiting middleware improvements."""

import os
from unittest.mock import MagicMock, patch

import pytest


def test_ip_detection_ignores_spoofed_header_without_proxy():
    """Without TRUSTED_PROXY, X-Real-IP should be ignored."""
    from app.middleware.rate_limit import _get_client_ip

    request = MagicMock()
    request.headers = {"X-Real-IP": "1.2.3.4", "X-Forwarded-For": "1.2.3.4"}
    request.client.host = "10.0.0.1"

    with patch.dict(os.environ, {}, clear=False):
        os.environ.pop("TRUSTED_PROXY", None)
        ip = _get_client_ip(request)
    assert ip == "10.0.0.1"


def test_ip_detection_trusts_header_with_proxy():
    """With TRUSTED_PROXY set, X-Forwarded-For should be used."""
    from app.middleware.rate_limit import _get_client_ip

    request = MagicMock()
    request.headers = {"X-Forwarded-For": "5.6.7.8, 10.0.0.1"}
    request.client.host = "10.0.0.1"

    with patch.dict(os.environ, {"TRUSTED_PROXY": "10.0.0.1"}):
        ip = _get_client_ip(request)
    assert ip == "5.6.7.8"


def test_login_rate_limit_values():
    """Login rate limit should be 3 per 5 minutes."""
    from app.middleware.rate_limit import RATE_LIMITS
    max_req, window = RATE_LIMITS["Login"]
    assert max_req == 3
    assert window == 300


def test_register_rate_limit_values():
    """Register rate limit should be 2 per 10 minutes."""
    from app.middleware.rate_limit import RATE_LIMITS
    max_req, window = RATE_LIMITS["Register"]
    assert max_req == 2
    assert window == 600
