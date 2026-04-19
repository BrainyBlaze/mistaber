"""Tests for SessionApiKey model shape (service tests come next)."""

from app.db.models import SessionApiKey


def test_session_api_key_has_expected_columns():
    cols = {c.name for c in SessionApiKey.__table__.columns}
    assert cols == {
        "id",
        "session_id",
        "key_hash",
        "created_at",
        "expires_at",
        "revoked_at",
        "last_used_at",
    }


def test_session_api_key_hash_is_unique():
    col = SessionApiKey.__table__.columns["key_hash"]
    assert col.unique is True
    assert col.nullable is False
