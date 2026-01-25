"""API request/response models."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class QueryRequest(BaseModel):
    """Query request body."""
    pattern: str


class QueryResponse(BaseModel):
    """Query response body."""
    results: List[Dict[str, Any]]
    count: int


class CompareRequest(BaseModel):
    """Compare request body."""
    pattern: str
    worlds: List[str]


class CompareResponse(BaseModel):
    """Compare response body."""
    results: Dict[str, List[Dict[str, Any]]]


class AnalyzeRequest(BaseModel):
    """Analyze request body."""
    scenario: str
    world: str = "base"


class ExplainRequest(BaseModel):
    """Explain request body."""
    atom: str
    world: str = "base"
    additional_facts: str = ""


class World(BaseModel):
    """World info."""
    id: str
    name: str
    parent: Optional[str]
    children: List[str]


class WorldsResponse(BaseModel):
    """Worlds response body."""
    worlds: List[World]


class Predicate(BaseModel):
    """Predicate info from registry."""
    name: str
    arity: int
    category: str
    signature: List[str]
    cwa: bool
    description: str


class Sort(BaseModel):
    """Sort (type) info."""
    name: str
    values: List[str]


class PredicatesResponse(BaseModel):
    """Predicates response body."""
    predicates: List[Predicate]
    sorts: List[Sort]
