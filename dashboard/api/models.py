"""API request/response models."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# ============================================================================
# Query Models
# ============================================================================


class QueryRequest(BaseModel):
    """Query request body.

    Executes an ASP pattern query against the loaded ontology.
    """

    pattern: str = Field(..., description="ASP atom pattern (e.g., 'world(X)', 'forbidden(W,A,S,C)')")
    world: Optional[str] = Field(None, description="World context for filtering results")
    policy: Optional[Dict[str, str]] = Field(None, description="Policy overrides for interpretation")


class QueryResponse(BaseModel):
    """Query response body."""

    results: List[Dict[str, Any]] = Field(..., description="Variable bindings for each match")
    count: int = Field(..., description="Total number of results")
    world: Optional[str] = Field(None, description="World context used")


# ============================================================================
# Compare Models
# ============================================================================


class CompareRequest(BaseModel):
    """Compare request body.

    Compares query results across multiple worlds.
    """

    pattern: str = Field(..., description="ASP atom pattern to compare")
    worlds: Optional[List[str]] = Field(
        None, description="Worlds to compare (None = all worlds)"
    )


class CompareResponse(BaseModel):
    """Compare response body."""

    results: Dict[str, List[Dict[str, Any]]] = Field(
        ..., description="Results keyed by world name"
    )
    pattern: str = Field(..., description="Pattern that was compared")


# ============================================================================
# Analyze Models
# ============================================================================


class AnalyzeRequest(BaseModel):
    """Analyze request body.

    Push-mode analysis: provide a scenario and get derived atoms.
    """

    scenario: str = Field(..., description="ASP code describing the scenario")
    world: str = Field("base", description="World context for analysis")
    filter_pattern: Optional[str] = Field(
        None, description="Optional pattern to filter derived atoms"
    )


class AnalyzeResponse(BaseModel):
    """Analyze response body."""

    world: str = Field(..., description="World context used")
    atoms: List[str] = Field(..., description="All derived atoms")
    filtered: Optional[List[str]] = Field(
        None, description="Atoms matching filter_pattern (if provided)"
    )
    scenario: str = Field(..., description="The scenario that was analyzed")


# ============================================================================
# Explain Models
# ============================================================================


class ExplainRequest(BaseModel):
    """Explain request body.

    Generate derivation tree for why an atom holds.
    """

    atom: str = Field(..., description="Atom to explain (e.g., 'forbidden(base,achiila,m1,ctx)')")
    world: str = Field("base", description="World context")
    additional_facts: str = Field("", description="Additional ASP facts for context")


class DerivationNode(BaseModel):
    """Node in derivation tree."""

    atom: str = Field(..., description="The derived atom")
    rule: Optional[str] = Field(None, description="Rule that derived this atom")
    children: List["DerivationNode"] = Field(
        default_factory=list, description="Supporting atoms"
    )


class ExplainResponse(BaseModel):
    """Explain response body."""

    atom: str = Field(..., description="Atom that was explained")
    holds: bool = Field(..., description="Whether the atom holds")
    world: str = Field(..., description="World context")
    tree: Optional[Dict[str, Any]] = Field(None, description="Derivation tree (if available)")
    method: str = Field(..., description="Explanation method used (xclingo2/basic)")


# ============================================================================
# Ask (Boolean Query) Models
# ============================================================================


class AskRequest(BaseModel):
    """Ask request body.

    Simple boolean query - does this atom hold?
    """

    atom: str = Field(..., description="Ground atom to check")
    world: Optional[str] = Field(None, description="World context")


class AskResponse(BaseModel):
    """Ask response body."""

    atom: str = Field(..., description="Atom that was checked")
    holds: bool = Field(..., description="Whether the atom holds")


# ============================================================================
# World Models
# ============================================================================


class World(BaseModel):
    """World info with statistics."""

    id: str = Field(..., description="World identifier")
    name: str = Field(..., description="Display name")
    parent: Optional[str] = Field(None, description="Parent world (inherits from)")
    children: List[str] = Field(default_factory=list, description="Child worlds")
    assertion_count: int = Field(0, description="Number of direct assertions")
    override_count: int = Field(0, description="Number of overrides from parent")


class WorldsResponse(BaseModel):
    """Worlds response body."""

    worlds: List[World] = Field(..., description="All worlds with relationships")


# ============================================================================
# Ontology Models
# ============================================================================


class Predicate(BaseModel):
    """Predicate info from registry."""

    name: str = Field(..., description="Predicate name")
    arity: int = Field(..., description="Number of arguments")
    category: str = Field(..., description="Category: normative, definitional, world, metadata")
    signature: List[str] = Field(..., description="Argument sorts/types")
    cwa: bool = Field(..., description="Closed-world assumption applies")
    description: str = Field(..., description="Human-readable description")


class Sort(BaseModel):
    """Sort (type) info."""

    name: str = Field(..., description="Sort name")
    values: List[str] = Field(..., description="Valid values for this sort")


class PredicatesResponse(BaseModel):
    """Predicates response body."""

    predicates: List[Predicate] = Field(..., description="All known predicates")
    sorts: List[Sort] = Field(..., description="All known sorts/types")


# ============================================================================
# Health Models
# ============================================================================


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(..., description="Service status: ok, degraded, error")
    service: str = Field(..., description="Service name")
    engine_loaded: bool = Field(..., description="Whether HsrsEngine is loaded")
    ontology_path: Optional[str] = Field(None, description="Loaded ontology path")
    atom_count: Optional[int] = Field(None, description="Number of atoms in model")
    error: Optional[str] = Field(None, description="Error message if status != ok")


# ============================================================================
# Artifact Models
# ============================================================================


class EncodingFile(BaseModel):
    """Single LP encoding file."""

    name: str = Field(..., description="File name")
    content: str = Field(..., description="File content")
    path: str = Field(..., description="Relative path")


class ExtractedRule(BaseModel):
    """Rule extracted from LP file."""

    text: str = Field(..., description="Full rule text")
    head: str = Field(..., description="Rule head")
    body: Optional[str] = Field(None, description="Rule body (None for facts)")
    type: str = Field(..., description="Rule type: rule or fact")


class EncodingResponse(BaseModel):
    """Encoding files for a reference."""

    reference: str = Field(..., description="Parsed reference string")
    exists: bool = Field(..., description="Whether encoding exists")
    files: List[EncodingFile] = Field(default_factory=list)
    rules: List[ExtractedRule] = Field(default_factory=list)
    predicates_used: List[str] = Field(default_factory=list)


class SourceTextResponse(BaseModel):
    """Source text for a reference."""

    reference: str = Field(..., description="Reference string (e.g., YD 87:3)")
    sefaria_reference: str = Field(..., description="Sefaria API reference format")
    sefaria_url: str = Field(..., description="Link to Sefaria")
    mechaber: Optional[Dict[str, Optional[str]]] = Field(
        None, description="Mechaber text (hebrew/english)"
    )
    rema: Optional[Dict[str, Optional[str]]] = Field(
        None, description="Rema text (hebrew/english)"
    )
    commentaries: List[Dict[str, Any]] = Field(
        default_factory=list, description="Available commentaries"
    )


class CorpusReference(BaseModel):
    """Available corpus reference."""

    reference: str = Field(..., description="Reference string")
    directory: str = Field(..., description="Directory name")
    file_count: int = Field(..., description="Number of LP files")
    files: List[str] = Field(default_factory=list, description="File names")


# ============================================================================
# Test Models
# ============================================================================


class TestCase(BaseModel):
    """Individual test case."""

    id: str = Field(..., description="Test identifier")
    name: str = Field(..., description="Human-readable test name")
    category: str = Field(
        ..., description="Category: positive, negative, edge, machloket, inheritance"
    )
    setup_facts: List[str] = Field(default_factory=list, description="Setup ASP facts")
    query: str = Field(..., description="Query to run")
    expected: Dict[str, Any] = Field(..., description="Expected outcomes")
    world: str = Field("base", description="World context")
    reference: Optional[str] = Field(None, description="Source reference if applicable")


class TestResult(BaseModel):
    """Result of running a test."""

    test_id: str = Field(..., description="Test identifier")
    passed: bool = Field(..., description="Whether test passed")
    expected: Dict[str, Any] = Field(..., description="Expected outcomes")
    actual: Dict[str, Any] = Field(..., description="Actual outcomes")
    diagnosis: Optional[str] = Field(None, description="Human-readable diagnosis")
    derivation: Optional[Dict[str, Any]] = Field(
        None, description="Derivation tree for failure analysis"
    )


class TestSuiteResponse(BaseModel):
    """Test suite execution results."""

    total: int = Field(..., description="Total tests")
    passed: int = Field(..., description="Passed tests")
    failed: int = Field(..., description="Failed tests")
    skipped: int = Field(..., description="Skipped tests")
    results: List[TestResult] = Field(default_factory=list, description="Individual results")
    pass_rate: float = Field(..., description="Pass percentage")


# ============================================================================
# Session & Checklist Models
# ============================================================================


class ChecklistItem(BaseModel):
    """Single checklist item."""

    id: str = Field(..., description="Item ID (e.g., H1, T2)")
    category: str = Field(
        ..., description="Category: halachic, technical, testing, quality"
    )
    label: str = Field(..., description="Short label")
    description: str = Field(..., description="Full description")
    signed: bool = Field(False, description="Whether signed off")
    signed_at: Optional[str] = Field(None, description="ISO timestamp")
    evidence: Optional[str] = Field(None, description="Evidence/notes")


class Session(BaseModel):
    """Validation session."""

    id: str = Field(..., description="Session UUID")
    reference: str = Field(
        ..., description="Reference being validated (e.g., YD 87:3)"
    )
    created_at: str = Field(..., description="ISO timestamp")
    updated_at: str = Field(..., description="ISO timestamp")
    status: str = Field(
        "in_progress", description="Status: in_progress, approved, rejected"
    )
    checklist: List[ChecklistItem] = Field(default_factory=list)
    notes: Optional[str] = Field(None, description="Session notes")


class SessionCreateRequest(BaseModel):
    """Create session request."""

    reference: str = Field(..., description="Reference to validate")


class ChecklistUpdateRequest(BaseModel):
    """Update checklist item request."""

    signed: bool = Field(..., description="Whether to sign off")
    evidence: Optional[str] = Field(None, description="Evidence/notes")


# Pydantic v2 requires this for self-referential models
DerivationNode.model_rebuild()
