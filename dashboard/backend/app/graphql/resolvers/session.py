# dashboard/backend/app/graphql/resolvers/session.py
"""Resolvers for session management queries and mutations."""

import uuid
from datetime import datetime
from typing import List, Optional

from app.graphql.types.session import Session, Phase, Checkpoint, Artifact

# In-memory session store (will be replaced with SQLite later)
_session_store: dict[str, Session] = {}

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


def get_sessions() -> List[Session]:
    """
    Get all sessions.

    Returns:
        List of all sessions
    """
    return list(_session_store.values())


def get_session(session_id: str) -> Optional[Session]:
    """
    Get a session by ID.

    Args:
        session_id: The session ID to look up

    Returns:
        Session if found, None otherwise
    """
    return _session_store.get(session_id)


def get_active_session() -> Optional[Session]:
    """
    Get the most recent active (non-committed) session.

    Returns:
        The active session if one exists, None otherwise
    """
    # Find sessions that are not in COMMIT phase
    active_sessions = [
        s for s in _session_store.values() if s.phase != Phase.COMMIT
    ]

    if not active_sessions:
        return None

    # Return the most recently created one
    return max(active_sessions, key=lambda s: s.created_at)


def create_session(seif: str) -> Session:
    """
    Create a new encoding session.

    Args:
        seif: The seif reference (e.g., "YD_89_1")

    Returns:
        The newly created session
    """
    session_id = str(uuid.uuid4())
    now = datetime.now()

    session = Session(
        id=session_id,
        seif=seif,
        phase=Phase.CORPUS_PREP,
        checkpoints=_create_initial_checkpoints(),
        artifacts=[],
        created_at=now,
    )

    _session_store[session_id] = session
    return session


def advance_phase(session_id: str) -> Optional[Session]:
    """
    Advance a session to the next phase.

    Args:
        session_id: The session ID to advance

    Returns:
        The updated session, or None if session not found or already at final phase
    """
    session = _session_store.get(session_id)
    if session is None:
        return None

    # Find current phase index
    try:
        current_index = PHASE_ORDER.index(session.phase)
    except ValueError:
        return None

    # Check if already at final phase
    if current_index >= len(PHASE_ORDER) - 1:
        return session

    # Mark current phase checkpoint as completed
    now = datetime.now()
    updated_checkpoints = []
    for cp in session.checkpoints:
        if cp.phase == session.phase:
            updated_checkpoints.append(
                Checkpoint(phase=cp.phase, completed=True, completed_at=now)
            )
        else:
            updated_checkpoints.append(cp)

    # Advance to next phase
    next_phase = PHASE_ORDER[current_index + 1]

    # Create updated session
    updated_session = Session(
        id=session.id,
        seif=session.seif,
        phase=next_phase,
        checkpoints=updated_checkpoints,
        artifacts=session.artifacts,
        created_at=session.created_at,
    )

    _session_store[session_id] = updated_session
    return updated_session


def clear_sessions() -> None:
    """Clear all sessions (useful for testing)."""
    _session_store.clear()
