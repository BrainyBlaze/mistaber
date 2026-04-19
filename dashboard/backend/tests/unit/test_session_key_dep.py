"""Tests for API-key / legacy-JWT dependency injection."""

from unittest.mock import MagicMock

import pytest
from app.api.deps.legacy_jwt import legacy_require_jwt
from fastapi import HTTPException


@pytest.mark.asyncio
async def test_legacy_require_jwt_missing_header_raises_401():
    request = MagicMock()
    request.headers = {}
    with pytest.raises(HTTPException) as exc:
        await legacy_require_jwt(session_id="s1", request=request, db=None)
    assert exc.value.status_code == 401
