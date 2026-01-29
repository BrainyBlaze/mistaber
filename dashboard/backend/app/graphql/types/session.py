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
    """An encoding session tracking workflow through phases."""

    id: str
    seif: str
    phase: Phase
    checkpoints: List[Checkpoint]
    artifacts: List[Artifact]
    created_at: datetime
