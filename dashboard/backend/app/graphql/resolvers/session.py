# dashboard/backend/app/graphql/resolvers/session.py
"""Resolvers for session management queries and mutations."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, List, Optional, cast

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from strawberry.types import Info

from app.db.database import AsyncSessionLocal
from app.db.models import Session as SessionModel
from app.db.models import User
from app.graphql.enums.health_state import HealthState
from app.graphql.types.session import (
    Artifact,
    Checkpoint,
    CheckpointDetail,
    CheckpointStatus,
    GitOperationLogEntry,
    Phase,
    Session,
    SessionNoteType,
    SessionStatus,
    SourceChainEntryType,
)
from app.services.auth_service import get_user_from_token, revoke_user_tokens
from app.services.email_service import send_admin_new_session, send_admin_session_finalized
from app.services.git_service import (
    commit_and_push_worktree,
    create_session_worktree,
    delete_remote_branch,
    merge_branch_into_main,
    push_worktree_branch,
    remove_worktree_by_path,
    restore_worktree_from_remote,
    sync_worktree,
)
from app.services.health_reconciler import REFRESH_TTL_SECONDS, refresh_session_health
from app.services.session_service import SessionService
from app.services.terminal_manager import terminal_manager

# Phase progression order
PHASE_ORDER = [
    Phase.CORPUS_PREP,
    Phase.HLL_ENCODE,
    Phase.VALIDATE,
    Phase.REVIEW,
    Phase.COMMIT,
]


def _create_initial_checkpoints() -> List[Checkpoint]:
    """Create initial checkpoints for all phases, all uncompleted."""
    return [Checkpoint(phase=phase, completed=False, completed_at=None) for phase in PHASE_ORDER]


def _session_model_to_type_basic(model: SessionModel) -> Session:
    """Convert SQLAlchemy Session model to GraphQL Session type (basic, no DB lookups).

    Legacy fallback that infers checkpoints from phase index.
    Prefer _session_model_to_type_full for complete workflow state.
    """
    # Parse phase from model's phase string
    try:
        phase = Phase(model.phase)
    except ValueError:
        phase = Phase.CORPUS_PREP

    # Parse status from model's status string
    try:
        status = SessionStatus(model.status)
    except ValueError:
        status = SessionStatus.INITIALIZING

    # For now, create checkpoints based on current phase
    checkpoints = []
    phase_index = PHASE_ORDER.index(phase) if phase in PHASE_ORDER else 0
    for i, p in enumerate(PHASE_ORDER):
        completed = i < phase_index
        completed_at = model.created_at if completed else None
        checkpoints.append(Checkpoint(phase=p, completed=completed, completed_at=completed_at))

    return Session(
        id=model.id,
        name=model.name,
        seif=model.seif,
        phase=phase,
        status=status,
        checkpoints=checkpoints,
        artifacts=[],
        created_at=model.created_at,
        branch_name=model.branch_name,
        worktree_path=model.worktree_path,
        terminal_id=f"session-{model.id}" if model.terminal_pid else None,
        terminal_active=model.terminal_pid is not None,
        agent_pid=model.terminal_pid,
        agent_active=model.terminal_pid is not None,
        error_message=model.error_message,
    )


async def _session_model_to_type_full(model: SessionModel, db: AsyncSession) -> Session:
    """Convert SQLAlchemy Session model to GraphQL Session type with full workflow state.

    Loads checkpoints, source chain, and notes from the database and maps them
    to the corresponding GraphQL types.
    """
    service = SessionService(db)

    # Load related data from DB
    db_checkpoints = await service.get_checkpoints(model.id)
    db_source_chain = await service.get_source_chain(model.id)
    db_notes = await service.get_notes(model.id)

    # Parse phase and status enums
    try:
        phase = Phase(model.phase)
    except ValueError:
        phase = Phase.CORPUS_PREP

    try:
        status = SessionStatus(model.status)
    except ValueError:
        status = SessionStatus.INITIALIZING

    # Derive actual phase from checkpoint data (more reliable than Session.phase
    # which may be stale if agent didn't call update_phase)
    checkpoint_phase_map = {cp.phase: cp for cp in db_checkpoints}
    phase_enum_values = ["corpus_prep", "hll_encode", "validate", "review", "commit"]
    checkpoint_keys = ["corpus-prep", "hll-encode", "validate", "review", "commit"]
    for i, cp_key in enumerate(checkpoint_keys):
        cp = checkpoint_phase_map.get(cp_key)
        if not cp:
            break
        if cp.status in ("approved", "complete", "tests_passed"):
            # This phase is done — next one is current
            if i + 1 < len(phase_enum_values):
                try:
                    phase = Phase(phase_enum_values[i + 1])
                except ValueError:
                    pass
        elif cp.status != "not_started":
            # Active phase (in_progress, pending_review, tests_failed, etc.)
            try:
                phase = Phase(phase_enum_values[i])
            except ValueError:
                pass
            break
        else:
            # not_started — this is where we are
            try:
                phase = Phase(phase_enum_values[i])
            except ValueError:
                pass
            break

    # Map DB checkpoints to CheckpointDetail GraphQL types
    checkpoint_details = []
    for cp in db_checkpoints:
        try:
            cp_status = CheckpointStatus(cp.status)
        except ValueError:
            cp_status = CheckpointStatus.NOT_STARTED

        checkpoint_details.append(
            CheckpointDetail(
                id=cp.id,
                phase=cp.phase,
                status=cp_status,
                approved_by=cp.approved_by,
                completed_at=cp.completed_at,
                artifacts=cast(Any, cp.artifacts),
                test_results=cast(Any, cp.test_results),
                compile_results=cast(Any, cp.compile_results),
                metadata=cast(Any, cp.checkpoint_metadata),
            )
        )

    # Map source chain entries to GraphQL types
    source_chain = [
        SourceChainEntryType(
            id=entry.id,
            tool=entry.tool,
            reference=entry.reference,
            category=entry.category,
            fetched=entry.fetched,
            timestamp=entry.timestamp,
        )
        for entry in db_source_chain
    ]

    # Map notes to GraphQL types
    notes = [
        SessionNoteType(
            id=n.id,
            phase=n.phase,
            note=n.note,
            timestamp=n.timestamp,
        )
        for n in db_notes
    ]

    # Build legacy checkpoint list for backward compatibility
    phase_index = PHASE_ORDER.index(phase) if phase in PHASE_ORDER else 0
    checkpoints = []
    for i, p in enumerate(PHASE_ORDER):
        # Check if a real checkpoint exists for this phase and is complete/approved
        matching = [cp for cp in db_checkpoints if cp.phase == p.value]
        if matching:
            cp = matching[0]
            completed = cp.status in ("approved", "complete")
            completed_at = cp.completed_at
        else:
            completed = i < phase_index
            completed_at = model.created_at if completed else None
        checkpoints.append(Checkpoint(phase=p, completed=completed, completed_at=completed_at))

    # Aggregate artifacts from checkpoint details
    all_artifacts: list[Artifact] = []
    for cp in db_checkpoints:
        if cp.artifacts and isinstance(cp.artifacts, list):
            for art in cp.artifacts:
                if isinstance(art, dict) and "path" in art:
                    all_artifacts.append(
                        Artifact(
                            path=art["path"],
                            type=art.get("type", "unknown"),
                            size=art.get("size", 0),
                        )
                    )
                elif isinstance(art, str):
                    # Simple string path format
                    all_artifacts.append(
                        Artifact(
                            path=art,
                            type=art.rsplit(".", 1)[-1] if "." in art else "unknown",
                            size=0,
                        )
                    )

    # Project health + soft-delete fields from model → GraphQL type
    try:
        health = HealthState(model.health)
    except ValueError:
        health = HealthState.HEALTHY

    return Session(
        id=model.id,
        name=model.name,
        seif=model.seif,
        phase=phase,
        status=status,
        checkpoints=checkpoints,
        artifacts=all_artifacts,
        created_at=model.created_at,
        branch_name=model.branch_name,
        worktree_path=model.worktree_path,
        terminal_id=f"session-{model.id}" if model.terminal_pid else None,
        terminal_active=model.terminal_pid is not None,
        agent_pid=model.terminal_pid,
        agent_active=model.terminal_pid is not None,
        error_message=model.error_message,
        # New workflow fields
        target_seif=model.target_seif,
        complexity_score=model.complexity_score,
        complexity_factors=cast(Any, model.complexity_factors),
        questions_pending=model.questions_pending,
        questions_resolved=model.questions_resolved,
        dependencies_data=cast(Any, model.dependencies),
        metrics=cast(Any, model.metrics),
        started=model.started,
        last_activity=model.last_activity,
        # New relationship fields
        checkpoint_details=checkpoint_details,
        source_chain=source_chain,
        notes=notes,
        # Health + soft-delete surfaces
        health=health,
        health_detail=model.error_message,
        last_health_check=model.last_health_check,
        deleted_at=model.deleted_at,
        deletion_reason=model.deletion_reason,
    )


async def get_current_user(db: AsyncSession, token: Optional[str]) -> Optional[User]:
    """Get current user from token using provided db session.

    Returns None if no token or invalid token.
    """
    if not token:
        return None
    return await get_user_from_token(db, token)


async def get_sessions(info: Info) -> List[Session]:
    """Get all sessions for the current user.

    Returns empty list if not authenticated.
    """
    token = info.context.get("token")

    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return []

        service = SessionService(db)
        sessions = await service.get_user_sessions(user.id)
        result = []
        for s in sessions:
            result.append(await _session_model_to_type_full(s, db))
        return result


async def get_my_deleted_sessions(info: Info) -> List[Session]:
    """Owner-scoped list of the caller's soft-deleted sessions."""
    token = info.context.get("token")
    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return []
        service = SessionService(db)
        rows = await service.get_user_deleted_sessions(user.id)
        result = []
        for s in rows:
            result.append(await _session_model_to_type_full(s, db))
        return result


async def restore_deleted_session(info: Info, session_id: str) -> Optional[Session]:
    """Undo soft-delete for a session the caller owns."""
    token = info.context.get("token")
    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return None
        service = SessionService(db)
        restored = await service.restore_deleted_session(session_id, user.id)
        if restored is None:
            return None
        return await _session_model_to_type_full(restored, db)


async def hard_delete_session(info: Info, session_id: str) -> bool:
    """Permanently delete a session row — only for unrecoverable or
    already-soft-deleted rows owned by the caller. See
    `SessionService.hard_delete_session` for the safety gate."""
    token = info.context.get("token")
    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return False
        service = SessionService(db)
        return await service.hard_delete_session(session_id, user.id)


async def session_git_audit(
    info: Info,
    session_id: str,
) -> List[GitOperationLogEntry]:
    """Owner-scoped git_operations_log entries for a session.

    Returns [] if the caller doesn't own the session (no error: avoids
    leaking session-existence).
    """
    from app.db.models import GitOperationLog
    from app.db.models import Session as SessionModel

    token = info.context.get("token")
    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return []
        owner_id = (
            await db.execute(select(SessionModel.user_id).where(SessionModel.id == session_id))
        ).scalar_one_or_none()
        if owner_id != user.id:
            return []
        rows = (
            (
                await db.execute(
                    select(GitOperationLog)
                    .where(GitOperationLog.session_id == session_id)
                    .order_by(GitOperationLog.created_at.desc())
                )
            )
            .scalars()
            .all()
        )
    return [
        GitOperationLogEntry(
            id=r.id,
            operation=r.operation,
            outcome=r.outcome,
            branch_name=r.branch_name,
            duration_ms=r.duration_ms,
            error=r.error,
            created_at=r.created_at,
        )
        for r in rows
    ]


async def get_session(
    info: Info,
    session_id: str,
    refresh_health: bool = False,
) -> Optional[Session]:
    """Get a session by ID (only if owned by current user).

    If `refresh_health` is True or the last health check is older than
    REFRESH_TTL_SECONDS, refresh health before returning.
    Returns None if not authenticated or not owner.
    """
    token = info.context.get("token")

    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return None

        service = SessionService(db)
        session = await service.get_session(session_id)
        if not session or session.user_id != user.id:
            return None

        last_check = session.last_health_check or datetime(1970, 1, 1, tzinfo=timezone.utc)
        # SQLite returns naive datetimes even for DateTime(timezone=True);
        # treat them as UTC so the subtraction is well-defined.
        if last_check.tzinfo is None:
            last_check = last_check.replace(tzinfo=timezone.utc)
        age = datetime.now(timezone.utc) - last_check
        if refresh_health or age > timedelta(seconds=REFRESH_TTL_SECONDS):
            await refresh_session_health(session)
            await db.commit()
            await db.refresh(session)

        return await _session_model_to_type_full(session, db)


async def get_active_session(info: Info) -> Optional[Session]:
    """Get the most recent active (non-committed) session for current user.

    Returns None if not authenticated or no active sessions.
    """
    token = info.context.get("token")

    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return None

        service = SessionService(db)
        sessions = await service.get_user_sessions(user.id)

        # Find sessions that are not committed
        active_sessions = [s for s in sessions if s.status not in ("committed", "error")]

        if not active_sessions:
            return None

        # Return the most recently created one
        latest = max(active_sessions, key=lambda s: s.created_at)
        return await _session_model_to_type_full(latest, db)


async def create_session(info: Info, name: str) -> Optional[Session]:
    """Create a new encoding session.

    Args:
        name: Session name (e.g., "YD 87:3" or any descriptive name)

    Returns None if not authenticated.
    """
    token = info.context.get("token")

    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return None

        # Use name as both name and seif for now
        session_name = name
        seif = name.replace(" ", "_").replace(":", "_")

        # Create git worktree for user isolation. Pass username (not user.id)
        # so session branches read as `session/<username>/<seif>` instead of
        # `session/<uuid>/<seif>` — easier to identify owner at a glance on
        # GitHub and in `git log`. Removal/restoration paths use the stored
        # `worktree_path` from the DB, so existing UUID-based sessions
        # continue to work unchanged.
        worktree_info = create_session_worktree(session_name, user.username)

        service = SessionService(db)
        session = await service.create_session(
            user_id=user.id,
            name=session_name,
            seif=seif,
            branch_name=worktree_info.branch_name if worktree_info.success else None,
            worktree_path=worktree_info.worktree_path if worktree_info.success else None,
        )

        # Mark as ready if worktree created, otherwise error
        if worktree_info.success:
            await service.set_session_ready(session.id)
        else:
            await service.set_session_error(
                session.id, worktree_info.error or "Failed to create worktree"
            )

        # Refresh to get updated status
        updated_session = await service.get_session(session.id)

        # Notify admin about new session
        send_admin_new_session(user.username, session_name)

        return (await _session_model_to_type_full(updated_session, db)) if updated_session else None


async def advance_phase(info: Info, session_id: str) -> Optional[Session]:
    """Advance a session to the next phase (if owned by current user).

    Returns None if not authenticated, not owner, or error.
    """
    token = info.context.get("token")

    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return None

        service = SessionService(db)
        session = await service.get_session(session_id)

        # Verify ownership
        if not session or session.user_id != user.id:
            return None

        # Find current phase and next phase
        try:
            current_phase = Phase(session.phase)
            current_index = PHASE_ORDER.index(current_phase)
        except (ValueError, IndexError):
            return None

        # Check if already at final phase
        if current_index >= len(PHASE_ORDER) - 1:
            return await _session_model_to_type_full(session, db)

        # Mark the current phase's checkpoint as approved
        current_checkpoint_key = current_phase.value.replace("_", "-")
        await service.update_checkpoint(session_id, current_checkpoint_key, status="approved")

        # Advance to next phase
        next_phase = PHASE_ORDER[current_index + 1]
        session = await service.update_session(session_id, phase=next_phase.value)

        # Notify admin when session reaches final phase (commit)
        if next_phase == Phase.COMMIT and session:
            send_admin_session_finalized(user.username, session.name, next_phase.value)

        return (await _session_model_to_type_full(session, db)) if session else None


async def sync_session(info: Info, session_id: str) -> Optional[Session]:
    """Sync a session's worktree from remote, restoring if missing.

    Returns None if not authenticated, not owner, or git error.
    """
    token = info.context.get("token")

    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return None

        service = SessionService(db)
        session = await service.get_session(session_id)

        if not session or session.user_id != user.id:
            return None

        if not session.branch_name:
            return None

        # If worktree is missing, restore from remote
        if not session.worktree_path or not Path(session.worktree_path).exists():
            restored = restore_worktree_from_remote(session)
            if not restored:
                await service.set_session_error(
                    session_id, "Failed to restore worktree from remote"
                )
                updated = await service.get_session(session_id)
                return (await _session_model_to_type_full(updated, db)) if updated else None
        else:
            # Worktree exists — fetch + reset to remote
            ok, err = sync_worktree(session.worktree_path, session.branch_name)
            if not ok:
                await service.set_session_error(session_id, err or "Sync failed")
                updated = await service.get_session(session_id)
                return (await _session_model_to_type_full(updated, db)) if updated else None

        # Clear any previous error state
        await service.update_session(session_id, status="ready", error_message=None)
        await service.add_note(
            session_id, session.phase or "corpus_prep", "Manual sync from remote by user"
        )

        updated = await service.get_session(session_id)
        return (await _session_model_to_type_full(updated, db)) if updated else None


async def publish_session(info: Info, session_id: str) -> Optional[Session]:
    """Push a session's worktree branch to remote origin.

    Returns None if not authenticated, not owner, or git error.
    """
    token = info.context.get("token")

    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return None

        service = SessionService(db)
        session = await service.get_session(session_id)

        if not session or session.user_id != user.id:
            return None

        if not session.worktree_path or not session.branch_name:
            return None

        ok, err = push_worktree_branch(session.worktree_path, session.branch_name)
        if not ok:
            await service.set_session_error(session_id, err or "Publish failed")
            updated = await service.get_session(session_id)
            return (await _session_model_to_type_full(updated, db)) if updated else None

        await service.add_note(
            session_id, session.phase or "corpus_prep", "Branch published to remote by user"
        )

        updated = await service.get_session(session_id)
        return (await _session_model_to_type_full(updated, db)) if updated else None


async def commit_session(info: Info, session_id: str, message: str) -> Optional[Session]:
    """Stage all changes, commit, and push in a session's worktree.

    Returns None if not authenticated, not owner, or git error.
    """
    token = info.context.get("token")

    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return None

        service = SessionService(db)
        session = await service.get_session(session_id)

        if not session or session.user_id != user.id:
            return None

        if not session.worktree_path:
            return None

        ok, err = commit_and_push_worktree(session.worktree_path, message)
        if not ok:
            await service.set_session_error(session_id, err or "Commit+push failed")
            updated = await service.get_session(session_id)
            return (await _session_model_to_type_full(updated, db)) if updated else None

        await service.add_note(
            session_id, session.phase or "corpus_prep", f"Manual commit+push: {message}"
        )

        updated = await service.get_session(session_id)
        return (await _session_model_to_type_full(updated, db)) if updated else None


async def merge_session(info: Info, session_id: str) -> Optional[Session]:
    """Merge a session's branch into main and push.

    Returns None if not authenticated, not owner, or git error.
    """
    token = info.context.get("token")

    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return None

        service = SessionService(db)
        session = await service.get_session(session_id)

        if not session or session.user_id != user.id:
            return None

        if not session.branch_name:
            return None

        ok, err = merge_branch_into_main(session.branch_name)
        if not ok:
            await service.set_session_error(session_id, err or "Merge failed")
            updated = await service.get_session(session_id)
            return (await _session_model_to_type_full(updated, db)) if updated else None

        await service.update_session(session_id, status="completed")
        await service.add_note(session_id, "commit", "Branch merged into main by user")

        updated = await service.get_session(session_id)
        return (await _session_model_to_type_full(updated, db)) if updated else None


async def delete_session(info: Info, session_id: str) -> bool:
    """Delete a session, cleaning up PTY, worktree, and remote branch.

    Returns False if not authenticated or not owner.
    """
    token = info.context.get("token")

    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return False

        service = SessionService(db)
        session = await service.get_session(session_id)

        if not session or session.user_id != user.id:
            return False

        # Kill PTY
        terminal_manager.detach(f"session-{session_id}")

        # Remove worktree
        if session.worktree_path:
            remove_worktree_by_path(session.worktree_path)

        # Delete remote branch (best-effort)
        if session.branch_name:
            delete_remote_branch(session.branch_name)

        # Revoke refresh tokens for the session's agent
        await revoke_user_tokens(db, user.id)

        # Delete from DB (cascading)
        await service.delete_session(session_id)
        return True
