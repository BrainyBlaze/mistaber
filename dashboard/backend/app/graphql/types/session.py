# dashboard/backend/app/graphql/types/session.py
"""GraphQL types for session management."""

from datetime import datetime
from enum import Enum
from typing import List, Optional

import strawberry
import strawberry.scalars

from app.graphql.enums.health_state import HealthState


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


@strawberry.enum
class CheckpointStatus(Enum):
    """Status of a workflow checkpoint."""

    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    TESTS_FAILED = "tests_failed"
    COMPILE_FAILED = "compile_failed"
    TESTS_PASSED = "tests_passed"
    COMPLETE = "complete"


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
class CheckpointDetail:
    """Detailed checkpoint with status, approvals, and results."""

    id: str
    phase: str
    status: CheckpointStatus
    approved_by: Optional[str] = None
    completed_at: Optional[datetime] = None
    artifacts: Optional[strawberry.scalars.JSON] = None
    test_results: Optional[strawberry.scalars.JSON] = None
    compile_results: Optional[strawberry.scalars.JSON] = None
    metadata: Optional[strawberry.scalars.JSON] = None


@strawberry.type
class SourceChainEntryType:
    """An entry in the source chain tracking fetched references."""

    id: str
    tool: str
    reference: str
    category: Optional[str] = None
    fetched: bool = True
    timestamp: datetime


@strawberry.type
class SessionNoteType:
    """A note attached to a session phase."""

    id: str
    phase: str
    note: str
    timestamp: datetime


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

    # New workflow fields
    target_seif: Optional[str] = None
    complexity_score: int = 0
    complexity_factors: Optional[strawberry.scalars.JSON] = None
    questions_pending: int = 0
    questions_resolved: int = 0
    dependencies_data: Optional[strawberry.scalars.JSON] = None
    metrics: Optional[strawberry.scalars.JSON] = None
    started: Optional[datetime] = None
    last_activity: Optional[datetime] = None

    # New relationship fields
    checkpoint_details: List[CheckpointDetail] = strawberry.field(default_factory=list)
    source_chain: List[SourceChainEntryType] = strawberry.field(default_factory=list)
    notes: List[SessionNoteType] = strawberry.field(default_factory=list)

    # Health + soft-delete surfaces
    health: HealthState = HealthState.HEALTHY
    health_detail: Optional[str] = None
    last_health_check: Optional[datetime] = None
    deleted_at: Optional[datetime] = None
    deletion_reason: Optional[str] = None


@strawberry.type
class GitOperationLogEntry:
    """A single entry in the git operations audit log for a session."""

    id: int
    operation: str
    outcome: str
    created_at: datetime
    branch_name: Optional[str] = None
    duration_ms: Optional[int] = None
    error: Optional[str] = None
