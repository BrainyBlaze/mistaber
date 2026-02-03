# dashboard/backend/app/graphql/types/session.py
"""GraphQL types for session management."""

import strawberry
from typing import List, Optional
from enum import Enum
from datetime import datetime


@strawberry.enum
class Phase(Enum):
    """Encoding workflow phases."""

    CORPUS_PREP = "corpus_prep"
    HLL_ENCODE = "hll_encode"
    VALIDATE = "validate"
    REVIEW = "review"
    COMMIT = "commit"


@strawberry.enum
class SessionStatus(Enum):
    """Session lifecycle status."""

    INITIALIZING = "initializing"
    READY = "ready"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ERROR = "error"


@strawberry.type
class Checkpoint:
    """A checkpoint marking completion of a phase."""

    phase: Phase
    completed: bool
    completed_at: Optional[datetime] = None


@strawberry.type
class Artifact:
    """An artifact produced during encoding."""

    path: str
    type: str
    size: int


@strawberry.type
class Session:
    """An encoding session with isolated git worktree and terminal."""

    id: str
    name: str
    seif: str
    phase: Phase
    status: SessionStatus
    checkpoints: List[Checkpoint]
    artifacts: List[Artifact]
    created_at: datetime

    # Git worktree info
    branch_name: Optional[str] = None
    worktree_path: Optional[str] = None

    # Terminal info
    terminal_id: Optional[str] = None
    terminal_active: bool = False

    # Claude Code agent info
    agent_pid: Optional[int] = None
    agent_active: bool = False

    # Error info
    error_message: Optional[str] = None
