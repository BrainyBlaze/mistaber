# dashboard/backend/app/graphql/types/sefaria.py
"""GraphQL types for Sefaria text integration."""

from typing import List, Optional

import strawberry


@strawberry.type
class SefariaLink:
    """Represents a cross-reference link to another text."""

    target_ref: str
    type: str
    snippet: Optional[str] = None


@strawberry.type
class SefariaText:
    """Represents a text passage from Sefaria."""

    reference: str
    hebrew: str
    english: Optional[str] = None
    links: List[SefariaLink] = strawberry.field(default_factory=list)
