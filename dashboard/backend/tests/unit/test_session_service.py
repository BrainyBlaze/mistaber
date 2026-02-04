# dashboard/backend/tests/unit/test_session_service.py
"""Tests for SessionService checkpoint, source chain, and notes CRUD.

TDD tests for Task 1.3 - extending SessionService with new methods.
"""

import pytest

from app.services.session_service import SessionService, CHECKPOINT_PHASES
from app.db.models import Checkpoint, SourceChainEntry, SessionNote


pytestmark = pytest.mark.asyncio


class TestCreateSessionCheckpoints:
    """Tests that create_session auto-creates checkpoint rows."""

    async def test_create_session_creates_checkpoints(self, test_session, test_user):
        """Verify that creating a session auto-creates 5 checkpoint rows."""
        svc = SessionService(test_session)
        session = await svc.create_session(
            user_id=test_user.id,
            name="Test Session",
            seif="YD_89_1",
        )

        checkpoints = await svc.get_checkpoints(session.id)
        assert len(checkpoints) == 5

        phases = {cp.phase for cp in checkpoints}
        assert phases == set(CHECKPOINT_PHASES)

        for cp in checkpoints:
            assert cp.status == "not_started"
            assert cp.session_id == session.id


class TestGetCheckpoint:
    """Tests for single checkpoint retrieval."""

    async def test_get_checkpoint(self, test_session, test_user):
        """Verify single checkpoint retrieval by session_id and phase."""
        svc = SessionService(test_session)
        session = await svc.create_session(
            user_id=test_user.id,
            name="Test Session",
            seif="YD_89_2",
        )

        cp = await svc.get_checkpoint(session.id, "corpus-prep")
        assert cp is not None
        assert cp.phase == "corpus-prep"
        assert cp.status == "not_started"

    async def test_get_checkpoint_not_found(self, test_session, test_user):
        """Verify None returned for non-existent phase."""
        svc = SessionService(test_session)
        session = await svc.create_session(
            user_id=test_user.id,
            name="Test Session",
            seif="YD_89_3",
        )

        cp = await svc.get_checkpoint(session.id, "nonexistent-phase")
        assert cp is None


class TestUpdateCheckpoint:
    """Tests for checkpoint update logic."""

    async def test_update_checkpoint(self, test_session, test_user):
        """Verify status and artifacts update on a checkpoint."""
        svc = SessionService(test_session)
        session = await svc.create_session(
            user_id=test_user.id,
            name="Test Session",
            seif="YD_89_4",
        )

        artifacts = {"file": "output.json", "lines": 42}
        cp = await svc.update_checkpoint(
            session.id, "corpus-prep",
            status="in_progress",
            artifacts=artifacts,
        )
        assert cp is not None
        assert cp.status == "in_progress"
        assert cp.artifacts == artifacts
        assert cp.completed_at is None  # not yet approved/complete

    async def test_update_checkpoint_approved_sets_completed_at(self, test_session, test_user):
        """Verify that setting status to 'approved' auto-sets completed_at."""
        svc = SessionService(test_session)
        session = await svc.create_session(
            user_id=test_user.id,
            name="Test Session",
            seif="YD_89_5",
        )

        cp = await svc.update_checkpoint(
            session.id, "corpus-prep",
            status="approved",
        )
        assert cp is not None
        assert cp.status == "approved"
        assert cp.completed_at is not None

    async def test_update_checkpoint_complete_sets_completed_at(self, test_session, test_user):
        """Verify that setting status to 'complete' auto-sets completed_at."""
        svc = SessionService(test_session)
        session = await svc.create_session(
            user_id=test_user.id,
            name="Test Session",
            seif="YD_89_6",
        )

        cp = await svc.update_checkpoint(
            session.id, "validate",
            status="complete",
        )
        assert cp is not None
        assert cp.completed_at is not None

    async def test_update_checkpoint_logs_event(self, test_session, test_user):
        """Verify that updating a checkpoint logs a CHECKPOINT_CHANGED event."""
        svc = SessionService(test_session)
        session = await svc.create_session(
            user_id=test_user.id,
            name="Test Session",
            seif="YD_89_7",
        )

        await svc.update_checkpoint(
            session.id, "hll-encode",
            status="in_progress",
        )

        # Re-fetch session with events loaded
        session = await svc.get_session(session.id)
        event_types = [e.event_type for e in session.events]
        assert "CHECKPOINT_CHANGED" in event_types

    async def test_update_checkpoint_not_found(self, test_session, test_user):
        """Verify None returned for non-existent checkpoint."""
        svc = SessionService(test_session)
        session = await svc.create_session(
            user_id=test_user.id,
            name="Test Session",
            seif="YD_89_8",
        )

        result = await svc.update_checkpoint(
            session.id, "nonexistent-phase",
            status="in_progress",
        )
        assert result is None


class TestSourceChain:
    """Tests for source chain entry CRUD."""

    async def test_add_source_chain_entry(self, test_session, test_user):
        """Verify source chain entry creation and retrieval."""
        svc = SessionService(test_session)
        session = await svc.create_session(
            user_id=test_user.id,
            name="Test Session",
            seif="YD_89_9",
        )

        entry = await svc.add_source_chain_entry(
            session.id,
            tool="sefaria",
            reference="YD 89:1",
            category="primary",
        )
        assert entry is not None
        assert entry.tool == "sefaria"
        assert entry.reference == "YD 89:1"
        assert entry.category == "primary"
        assert entry.session_id == session.id
        assert entry.timestamp is not None

    async def test_get_source_chain(self, test_session, test_user):
        """Verify multiple entries retrieved in timestamp order."""
        svc = SessionService(test_session)
        session = await svc.create_session(
            user_id=test_user.id,
            name="Test Session",
            seif="YD_89_10",
        )

        await svc.add_source_chain_entry(session.id, "sefaria", "YD 89:1", "primary")
        await svc.add_source_chain_entry(session.id, "hebrewbooks", "Shakh 89:1", "commentary")

        entries = await svc.get_source_chain(session.id)
        assert len(entries) == 2
        assert entries[0].tool == "sefaria"
        assert entries[1].tool == "hebrewbooks"


class TestNotes:
    """Tests for session notes CRUD."""

    async def test_add_note(self, test_session, test_user):
        """Verify note creation and retrieval."""
        svc = SessionService(test_session)
        session = await svc.create_session(
            user_id=test_user.id,
            name="Test Session",
            seif="YD_89_11",
        )

        note = await svc.add_note(
            session.id,
            phase="corpus-prep",
            note="Found ambiguous source text",
        )
        assert note is not None
        assert note.phase == "corpus-prep"
        assert note.note == "Found ambiguous source text"
        assert note.session_id == session.id
        assert note.timestamp is not None

    async def test_get_notes(self, test_session, test_user):
        """Verify multiple notes retrieved in timestamp order."""
        svc = SessionService(test_session)
        session = await svc.create_session(
            user_id=test_user.id,
            name="Test Session",
            seif="YD_89_12",
        )

        await svc.add_note(session.id, "corpus-prep", "Note 1")
        await svc.add_note(session.id, "hll-encode", "Note 2")

        notes = await svc.get_notes(session.id)
        assert len(notes) == 2
        assert notes[0].note == "Note 1"
        assert notes[1].note == "Note 2"


class TestGetFullState:
    """Tests for the get_full_state method."""

    async def test_get_full_state(self, test_session, test_user):
        """Verify complete state dict structure."""
        svc = SessionService(test_session)
        session = await svc.create_session(
            user_id=test_user.id,
            name="Test Session",
            seif="YD_89_13",
        )

        # Add some data
        await svc.add_source_chain_entry(session.id, "sefaria", "YD 89:1", "primary")
        await svc.add_note(session.id, "corpus-prep", "Test note")
        await svc.update_checkpoint(session.id, "corpus-prep", status="in_progress")

        state = await svc.get_full_state(session.id)
        assert state is not None

        # Check top-level keys
        assert "id" in state
        assert "phase" in state
        assert "status" in state
        assert "checkpoints" in state
        assert "source_chain" in state
        assert "notes" in state
        assert "metrics" in state
        assert "seif" in state

        # Check checkpoints structure
        assert len(state["checkpoints"]) == 5
        cp0 = state["checkpoints"][0]
        assert "phase" in cp0
        assert "status" in cp0

        # Check source chain
        assert len(state["source_chain"]) == 1
        assert state["source_chain"][0]["tool"] == "sefaria"

        # Check notes
        assert len(state["notes"]) == 1
        assert state["notes"][0]["note"] == "Test note"

    async def test_get_full_state_not_found(self, test_session, test_user):
        """Verify None returned for non-existent session."""
        svc = SessionService(test_session)
        state = await svc.get_full_state("nonexistent-id")
        assert state is None
