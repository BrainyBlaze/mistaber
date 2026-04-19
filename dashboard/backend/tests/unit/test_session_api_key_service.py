"""Tests for SessionApiKey model shape (service tests come next)."""

import hashlib
import uuid

import pytest
from app.db.models import Session, SessionApiKey
from app.services import session_api_key_service
from sqlalchemy import select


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


@pytest.mark.asyncio
async def test_mint_returns_plaintext_and_persists_hash(test_session, test_user):
    # Arrange: a session owned by the test user
    sess = Session(
        id=str(uuid.uuid4()),
        user_id=test_user.id,
        name="test-session",
        seif="87:3",
        status="active",
    )
    test_session.add(sess)
    await test_session.commit()

    # Act
    plaintext, row = await session_api_key_service.mint(
        test_session, session_id=sess.id, ttl=None
    )

    # Assert
    assert isinstance(plaintext, str)
    assert len(plaintext) >= 40
    expected = hashlib.sha256(plaintext.encode()).hexdigest()
    assert row.key_hash == expected
    assert row.session_id == sess.id
    assert row.expires_at is None
    assert row.revoked_at is None

    # Verify persistence
    stored = (
        await test_session.execute(
            select(SessionApiKey).where(SessionApiKey.id == row.id)
        )
    ).scalar_one()
    assert stored.key_hash == expected


@pytest.mark.asyncio
async def test_revoke_marks_row(test_session, test_user):
    sess = Session(
        id=str(uuid.uuid4()),
        user_id=test_user.id,
        name="test-session",
        seif="87:3",
        status="active",
    )
    test_session.add(sess)
    await test_session.commit()

    _, row = await session_api_key_service.mint(test_session, session_id=sess.id)

    await session_api_key_service.revoke(test_session, key_id=row.id)

    refreshed = (
        await test_session.execute(
            select(SessionApiKey).where(SessionApiKey.id == row.id)
        )
    ).scalar_one()
    assert refreshed.revoked_at is not None


@pytest.mark.asyncio
async def test_get_by_hash_returns_row(test_session, test_user):
    sess = Session(
        id=str(uuid.uuid4()),
        user_id=test_user.id,
        name="test-session",
        seif="87:3",
        status="active",
    )
    test_session.add(sess)
    await test_session.commit()

    plaintext, minted = await session_api_key_service.mint(
        test_session, session_id=sess.id
    )
    key_hash = hashlib.sha256(plaintext.encode()).hexdigest()

    found = await session_api_key_service.get_by_hash(
        test_session, key_hash=key_hash
    )
    assert found is not None
    assert found.id == minted.id


@pytest.mark.asyncio
async def test_get_by_hash_returns_none_for_unknown(test_session):
    found = await session_api_key_service.get_by_hash(
        test_session, key_hash="0" * 64
    )
    assert found is None
