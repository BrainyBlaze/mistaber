# dashboard/backend/app/services/session_service.py
"""Session management service with SQLAlchemy persistence."""

from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Checkpoint, Session, SessionEvent, SessionNote, SourceChainEntry
from app.services.session_cleanup import enqueue_cleanup

CHECKPOINT_PHASES = ["corpus-prep", "hll-encode", "validate", "review", "commit"]


class SessionService:
    """Service for managing encoding sessions."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_session(
        self,
        user_id: str,
        name: str,
        seif: str,
        branch_name: Optional[str] = None,
        worktree_path: Optional[str] = None,
    ) -> Session:
        """Create a new session with auto-created checkpoint rows."""
        session = Session(
            user_id=user_id,
            name=name,
            seif=seif,
            branch_name=branch_name,
            worktree_path=worktree_path,
            status="initializing",
        )
        self.db.add(session)
        await self.db.commit()
        await self.db.refresh(session)

        # Auto-create checkpoint rows (one per phase)
        for phase in CHECKPOINT_PHASES:
            checkpoint = Checkpoint(
                session_id=session.id,
                phase=phase,
                status="not_started",
            )
            self.db.add(checkpoint)
        await self.db.commit()
        await self.db.refresh(session)

        # Log creation event
        await self._log_event(session.id, "CREATED", new_value={"name": name, "seif": seif})

        return session

    # -- Checkpoint methods --------------------------------------------------

    async def get_checkpoints(self, session_id: str) -> List[Checkpoint]:
        """Get all checkpoints for a session, ordered by phase."""
        result = await self.db.execute(
            select(Checkpoint).where(Checkpoint.session_id == session_id).order_by(Checkpoint.phase)
        )
        return list(result.scalars().all())

    async def get_checkpoint(self, session_id: str, phase: str) -> Optional[Checkpoint]:
        """Get a single checkpoint by session_id and phase."""
        result = await self.db.execute(
            select(Checkpoint).where(Checkpoint.session_id == session_id, Checkpoint.phase == phase)
        )
        return result.scalar_one_or_none()

    async def update_checkpoint(
        self,
        session_id: str,
        phase: str,
        **kwargs,
    ) -> Optional[Checkpoint]:
        """Update checkpoint fields.

        If status changes to 'approved' or 'complete', auto-sets completed_at.
        Logs a CHECKPOINT_CHANGED event.
        """
        checkpoint = await self.get_checkpoint(session_id, phase)
        if not checkpoint:
            return None

        old_values = {}
        new_values = {}

        for key, value in kwargs.items():
            if hasattr(checkpoint, key):
                old_values[key] = getattr(checkpoint, key)
                setattr(checkpoint, key, value)
                new_values[key] = value

        # Auto-set completed_at when status becomes approved or complete
        new_status = kwargs.get("status")
        if new_status in ("approved", "complete"):
            checkpoint.completed_at = datetime.now(timezone.utc)

        await self.db.commit()
        await self.db.refresh(checkpoint)

        # Auto-sync session phase and status based on checkpoint changes
        if new_status:
            await self._sync_session_from_checkpoint(session_id, phase, new_status)

        # Log checkpoint change event
        if new_values:
            await self._log_event(
                session_id,
                "CHECKPOINT_CHANGED",
                old_value={"phase": phase, **old_values},
                new_value={"phase": phase, **new_values},
            )

        return checkpoint

    async def _sync_session_from_checkpoint(
        self, session_id: str, checkpoint_phase: str, new_status: str
    ):
        """Auto-sync Session.phase and status when a checkpoint changes.

        - When a checkpoint moves to in_progress: set Session.phase to that phase
          and activate the session if it was ready/initializing.
        - When a checkpoint is approved/complete: advance Session.phase to the next
          phase. If the final phase is completed, mark the session as completed.
        """
        session = await self.get_session(session_id)
        if not session:
            return

        # Convert checkpoint phase (kebab-case) to Session.phase (underscore)
        phase_enum_value = checkpoint_phase.replace("-", "_")
        updates: dict = {}

        if new_status == "in_progress":
            updates["phase"] = phase_enum_value
            if session.status in ("ready", "initializing"):
                updates["status"] = "active"
        elif new_status in ("approved", "complete", "tests_passed"):
            try:
                idx = CHECKPOINT_PHASES.index(checkpoint_phase)
                if idx < len(CHECKPOINT_PHASES) - 1:
                    next_phase = CHECKPOINT_PHASES[idx + 1].replace("-", "_")
                    updates["phase"] = next_phase
                else:
                    # Final phase completed
                    updates["status"] = "completed"
            except ValueError:
                pass

        if updates:
            await self.update_session(session_id, **updates)

    # -- Source chain methods ------------------------------------------------

    async def get_source_chain(self, session_id: str) -> List[SourceChainEntry]:
        """Get all source chain entries for a session, ordered by timestamp."""
        result = await self.db.execute(
            select(SourceChainEntry)
            .where(SourceChainEntry.session_id == session_id)
            .order_by(SourceChainEntry.timestamp)
        )
        return list(result.scalars().all())

    async def add_source_chain_entry(
        self,
        session_id: str,
        tool: str,
        reference: str,
        category: Optional[str] = None,
    ) -> SourceChainEntry:
        """Add a new source chain entry to a session."""
        entry = SourceChainEntry(
            session_id=session_id,
            tool=tool,
            reference=reference,
            category=category,
        )
        self.db.add(entry)
        await self.db.commit()
        await self.db.refresh(entry)
        return entry

    # -- Notes methods -------------------------------------------------------

    async def get_notes(self, session_id: str) -> List[SessionNote]:
        """Get all notes for a session, ordered by timestamp."""
        result = await self.db.execute(
            select(SessionNote)
            .where(SessionNote.session_id == session_id)
            .order_by(SessionNote.timestamp)
        )
        return list(result.scalars().all())

    async def add_note(
        self,
        session_id: str,
        phase: str,
        note: str,
    ) -> SessionNote:
        """Add a new note to a session."""
        session_note = SessionNote(
            session_id=session_id,
            phase=phase,
            note=note,
        )
        self.db.add(session_note)
        await self.db.commit()
        await self.db.refresh(session_note)
        return session_note

    # -- Full state ----------------------------------------------------------

    async def get_full_state(self, session_id: str) -> Optional[dict]:
        """Return complete session state as a dict.

        Includes phase, status, checkpoints, source chain, notes, metrics, etc.
        """
        session = await self.get_session(session_id)
        if not session:
            return None

        checkpoints = await self.get_checkpoints(session_id)
        source_chain = await self.get_source_chain(session_id)
        notes = await self.get_notes(session_id)

        return {
            "id": session.id,
            "name": session.name,
            "seif": session.seif,
            "phase": session.phase,
            "status": session.status,
            "branch_name": session.branch_name,
            "worktree_path": session.worktree_path,
            "created_at": session.created_at.isoformat() if session.created_at else None,
            "updated_at": session.updated_at.isoformat() if session.updated_at else None,
            "error_message": session.error_message,
            "target_seif": session.target_seif,
            "complexity_score": session.complexity_score,
            "complexity_factors": session.complexity_factors,
            "questions_pending": session.questions_pending,
            "questions_resolved": session.questions_resolved,
            "dependencies": session.dependencies,
            "metrics": session.metrics,
            "checkpoints": [
                {
                    "phase": cp.phase,
                    "status": cp.status,
                    "approved_by": cp.approved_by,
                    "completed_at": cp.completed_at.isoformat() if cp.completed_at else None,
                    "artifacts": cp.artifacts,
                    "test_results": cp.test_results,
                    "compile_results": cp.compile_results,
                    "checkpoint_metadata": cp.checkpoint_metadata,
                }
                for cp in checkpoints
            ],
            "source_chain": [
                {
                    "id": entry.id,
                    "tool": entry.tool,
                    "reference": entry.reference,
                    "category": entry.category,
                    "fetched": entry.fetched,
                    "timestamp": entry.timestamp.isoformat() if entry.timestamp else None,
                }
                for entry in source_chain
            ],
            "notes": [
                {
                    "id": n.id,
                    "phase": n.phase,
                    "note": n.note,
                    "timestamp": n.timestamp.isoformat() if n.timestamp else None,
                }
                for n in notes
            ],
        }

    # -- Existing methods (unchanged) ----------------------------------------

    async def get_session(self, session_id: str) -> Optional[Session]:
        """Get session by ID."""
        result = await self.db.execute(
            select(Session).where(Session.id == session_id).options(selectinload(Session.events))
        )
        return result.scalar_one_or_none()

    async def get_user_sessions(self, user_id: str) -> List[Session]:
        """Get all non-soft-deleted sessions for a user."""
        result = await self.db.execute(
            select(Session)
            .where(Session.user_id == user_id)
            .where(Session.deleted_at.is_(None))
            .order_by(Session.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_user_deleted_sessions(self, user_id: str) -> List[Session]:
        """Get soft-deleted sessions for a user, newest-first."""
        result = await self.db.execute(
            select(Session)
            .where(Session.user_id == user_id)
            .where(Session.deleted_at.is_not(None))
            .order_by(Session.deleted_at.desc())
        )
        return list(result.scalars().all())

    async def restore_deleted_session(self, session_id: str, user_id: str) -> Optional[Session]:
        """Undo soft-delete for a session owned by user_id.

        Returns the session on success; None if not found, not owned, or
        not deleted. Sets health to 'unrecoverable' so the next
        reconciliation refreshes it against actual disk/remote state.
        """
        session = await self.get_session(session_id)
        if not session or session.user_id != user_id or session.deleted_at is None:
            return None
        session.deleted_at = None
        session.deletion_reason = None
        session.health = "unrecoverable"
        await self.db.commit()
        await self.db.refresh(session)
        return session

    async def hard_delete_session(self, session_id: str, user_id: str) -> bool:
        """Permanently remove a session row from the DB.

        **Breaks invariant I1 intentionally.** This is the only path that
        calls `db.delete()` on a session. Gated to:
          - Owner only (`session.user_id == user_id`).
          - Sessions that are genuinely irrecoverable — either
            `health == "unrecoverable"` (both worktree and remote branch
            already gone) or already soft-deleted (`deleted_at IS NOT NULL`).

        Returns False if not found, not owned, or the session is still
        recoverable (healthy / stale / missing_worktree / missing_branch
        with no prior soft-delete). In those cases the user should go
        through the normal two-phase delete first — preventing accidental
        data loss on a session that could still be restored from origin.
        """
        session = await self.get_session(session_id)
        if not session or session.user_id != user_id:
            return False
        if session.deleted_at is None and session.health != "unrecoverable":
            return False
        await self.db.delete(session)
        await self.db.commit()
        return True

    async def update_session(self, session_id: str, **kwargs) -> Optional[Session]:
        """Update session fields."""
        session = await self.get_session(session_id)
        if not session:
            return None

        old_values = {}
        new_values = {}

        for key, value in kwargs.items():
            if hasattr(session, key):
                old_values[key] = getattr(session, key)
                setattr(session, key, value)
                new_values[key] = value

        session.updated_at = datetime.now(timezone.utc)
        await self.db.commit()
        await self.db.refresh(session)

        # Log update event
        if new_values:
            event_type = "STATUS_CHANGED" if "status" in new_values else "UPDATED"
            if "phase" in new_values:
                event_type = "PHASE_CHANGED"
            await self._log_event(
                session_id, event_type, old_value=old_values, new_value=new_values
            )

        return session

    async def update_terminal_info(
        self,
        session_id: str,
        terminal_pid: Optional[int] = None,
        claude_session_id: Optional[str] = None,
    ) -> Optional[Session]:
        """Update terminal-related fields."""
        return await self.update_session(
            session_id,
            terminal_pid=terminal_pid,
            claude_session_id=claude_session_id,
        )

    async def set_session_ready(self, session_id: str) -> Optional[Session]:
        """Mark session as ready."""
        return await self.update_session(session_id, status="ready")

    async def set_session_error(self, session_id: str, error_message: str) -> Optional[Session]:
        """Mark session as error with message."""
        return await self.update_session(session_id, status="error", error_message=error_message)

    async def delete_session(
        self,
        session_id: str,
        reason: str = "user_requested",
    ) -> bool:
        """Two-phase delete: sync soft-delete + async cleanup.

        Sets deleted_at and enqueues background physical cleanup. Returns
        quickly regardless of git/FS state.
        """
        session = await self.get_session(session_id)
        if not session:
            return False

        session.deleted_at = datetime.now(timezone.utc)
        session.deletion_reason = reason
        session.health = "deleted"
        await self.db.commit()

        await enqueue_cleanup(
            session_id=session.id,
            session_name=session.name,
            worktree_path=session.worktree_path,
            branch_name=session.branch_name,
        )
        return True

    async def _log_event(
        self,
        session_id: str,
        event_type: str,
        old_value: Optional[dict] = None,
        new_value: Optional[dict] = None,
        event_metadata: Optional[dict] = None,
    ) -> SessionEvent:
        """Log a session event."""
        event = SessionEvent(
            session_id=session_id,
            event_type=event_type,
            old_value=old_value,
            new_value=new_value,
            event_metadata=event_metadata,
        )
        self.db.add(event)
        await self.db.commit()
        return event

    async def log_terminal_event(
        self,
        session_id: str,
        event_type: str,
        event_metadata: Optional[dict] = None,
    ) -> SessionEvent:
        """Log terminal-related event (STARTED, CRASHED, RESTARTED, etc.)."""
        return await self._log_event(
            session_id, f"TERMINAL_{event_type}", event_metadata=event_metadata
        )
