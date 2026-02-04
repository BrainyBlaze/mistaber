# dashboard/backend/app/graphql/resolvers/session.py
"""Resolvers for session management queries and mutations."""

from typing import List, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from strawberry.types import Info

from app.db.database import AsyncSessionLocal
from app.db.models import Session as SessionModel, User
from app.services.session_service import SessionService
from app.services.git_service import create_session_worktree
from app.services.auth_service import get_user_from_token
from app.graphql.types.session import Session, Phase, Checkpoint, Artifact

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
    return [
        Checkpoint(phase=phase, completed=False, completed_at=None)
        for phase in PHASE_ORDER
    ]


def _session_model_to_type(model: SessionModel) -> Session:
    """Convert SQLAlchemy Session model to GraphQL Session type."""
    from app.graphql.types.session import SessionStatus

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
        artifacts=[],  # Artifacts not stored in DB yet
        created_at=model.created_at,
        branch_name=model.branch_name,
        worktree_path=model.worktree_path,
        terminal_id=f"session-{model.id}" if model.terminal_pid else None,
        terminal_active=model.terminal_pid is not None,
        agent_pid=model.terminal_pid,
        agent_active=model.terminal_pid is not None,
        error_message=model.error_message,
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
        return [_session_model_to_type(s) for s in sessions]


async def get_session(info: Info, session_id: str) -> Optional[Session]:
    """Get a session by ID (only if owned by current user).

    Returns None if not authenticated or not owner.
    """
    token = info.context.get("token")

    async with AsyncSessionLocal() as db:
        user = await get_current_user(db, token)
        if not user:
            return None

        service = SessionService(db)
        session = await service.get_session(session_id)
        if session and session.user_id == user.id:
            return _session_model_to_type(session)
        return None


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
        active_sessions = [
            s for s in sessions if s.status not in ("committed", "error")
        ]

        if not active_sessions:
            return None

        # Return the most recently created one
        latest = max(active_sessions, key=lambda s: s.created_at)
        return _session_model_to_type(latest)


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

        # Create git worktree for user isolation
        worktree_info = create_session_worktree(session_name, user.id)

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
            await service.set_session_error(session.id, worktree_info.error or "Failed to create worktree")

        # Refresh to get updated status
        session = await service.get_session(session.id)
        return _session_model_to_type(session) if session else None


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
            return _session_model_to_type(session)

        # Advance to next phase
        next_phase = PHASE_ORDER[current_index + 1]
        session = await service.update_session(session_id, phase=next_phase.value)

        return _session_model_to_type(session) if session else None
