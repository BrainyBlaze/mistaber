"""HealthState enum surfaced via GraphQL and stored as a string on Session."""

from enum import Enum

import strawberry


@strawberry.enum
class HealthState(Enum):
    HEALTHY = "healthy"
    STALE = "stale"
    MISSING_WORKTREE = "missing_worktree"
    MISSING_BRANCH = "missing_branch"
    UNRECOVERABLE = "unrecoverable"
    DELETED = "deleted"
