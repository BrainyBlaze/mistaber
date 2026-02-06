# dashboard/backend/app/graphql/types/corpus.py
"""GraphQL types for corpus coverage (Shulchan Aruch encoding progress)."""

from typing import List, Optional

import strawberry


@strawberry.type
class EncodedSeif:
    """A single encoded seif from the corpus manifest."""

    reference: str  # e.g., "YD 89:1"
    siman: int
    seif: Optional[int]
    file: str
    description: str
    status: str  # "passed", "partial", "in_progress"
    rules_count: Optional[int] = None
    makor_count: Optional[int] = None
    tests_passed: Optional[int] = None
    tests_total: Optional[int] = None
    encoded_date: Optional[str] = None
    session_id: Optional[str] = None


@strawberry.type
class CorpusSection:
    """A section of Yoreh De'ah (e.g., Dam, Melicha, Basar Bechalav)."""

    id: str
    name: str
    name_hebrew: str
    siman_range: str  # e.g., "87-97"
    siman_start: int
    siman_end: int
    total_simanim: int
    encoded_simanim: int
    total_seifim: int
    encoded_seifim: int
    percent: float


@strawberry.type
class CorpusProgress:
    """Overall progress of corpus encoding."""

    total_simanim_started: int
    total_seifim_encoded: int
    total_rules: int
    total_makor: int
    percent_complete: float


@strawberry.type
class CorpusCoverage:
    """Complete corpus coverage data from manifest."""

    version: str
    last_updated: str
    progress: CorpusProgress
    sections: List[CorpusSection]
    encoded_seifim: List[EncodedSeif]
