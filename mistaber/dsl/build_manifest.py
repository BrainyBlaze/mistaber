"""BuildManifest — collects declaration directives across parsed .hll files.

Aggregates @declare, @sort, @enum, @world_def, @interprets, @interpretation,
@subsort directives into a single manifest for base.yaml merging.
Performs conflict detection (arity mismatch, domain mismatch, etc.).
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from mistaber.dsl.compiler.parser import (
    DeclareDirective,
    EnumDirective,
    ParseResult,
    SortDirective,
    WorldDefDirective,
)


class BuildManifestError(Exception):
    """Raised when building the manifest fails due to conflicts."""

    pass


@dataclass
class ManifestPredicate:
    """A predicate declaration from @declare with provenance."""

    name: str
    arity: int
    signature: List[str]
    hebrew: str
    english: str
    cwa: bool = True
    mandatory: bool = False
    derived: bool = False
    note: Optional[str] = None
    safe_negation: bool = False
    source_file: str = ""


@dataclass
class ManifestSort:
    """A sort declaration from @sort with provenance."""

    name: str
    domain: str
    description: str
    source_file: str = ""


@dataclass
class ManifestSubsort:
    """A subsort declaration from @subsort."""

    child: str
    parent: str
    source_file: str = ""


@dataclass
class ManifestEnum:
    """An enum declaration from @enum."""

    name: str
    values: List[str]
    source_file: str = ""


@dataclass
class ManifestWorld:
    """A world definition from @world_def."""

    name: str
    parents: List[str]
    era: Optional[str] = None
    endorsement: str = "default"
    awareness: List[str] = field(default_factory=list)
    encoding_note: Optional[str] = None
    source_file: str = ""


@dataclass
class ManifestInterprets:
    """An interprets declaration from @interprets."""

    commentator: str
    target: str
    source_file: str = ""


@dataclass
class ManifestInterpretation:
    """An interpretation declaration from @interpretation."""

    commentator: str
    rule_id: str
    action: str
    condition: str
    source_file: str = ""


@dataclass
class BuildManifest:
    """Aggregated declaration directives from all .hll files.

    Collects directives with conflict detection:
    - Same predicate name, different arity → error
    - Same sort name, different domain → error
    - Same world name, different parents → error
    - Same name, same definition → idempotent (skip)
    """

    predicates: Dict[str, ManifestPredicate] = field(default_factory=dict)
    sorts: Dict[str, ManifestSort] = field(default_factory=dict)
    subsorts: List[ManifestSubsort] = field(default_factory=list)
    enums: Dict[str, ManifestEnum] = field(default_factory=dict)
    worlds: Dict[str, ManifestWorld] = field(default_factory=dict)
    interprets: List[ManifestInterprets] = field(default_factory=list)
    interpretations: List[ManifestInterpretation] = field(default_factory=list)

    def add_from_parse_result(self, ast: ParseResult, source_file: str) -> None:
        """Collect all declaration directives from a parsed file.

        Args:
            ast: ParseResult from HLLParser
            source_file: Path to the .hll file (for provenance tracking)

        Raises:
            BuildManifestError: On conflicts (arity mismatch, domain mismatch, etc.)
        """
        for decl in ast.declares:
            self._add_predicate(decl, source_file)

        for sort_dir in ast.sorts:
            self._add_sort(sort_dir, source_file)

        for sub in ast.subsorts:
            self.subsorts.append(
                ManifestSubsort(child=sub.child, parent=sub.parent, source_file=source_file)
            )

        for enum_dir in ast.enums:
            self._add_enum(enum_dir, source_file)

        for wd in ast.world_defs:
            self._add_world(wd, source_file)

        for interp in ast.interprets_list:
            self.interprets.append(
                ManifestInterprets(
                    commentator=interp.commentator,
                    target=interp.target,
                    source_file=source_file,
                )
            )

        for interpretation in ast.interpretations:
            self.interpretations.append(
                ManifestInterpretation(
                    commentator=interpretation.commentator,
                    rule_id=interpretation.rule_id,
                    action=interpretation.action,
                    condition=interpretation.condition,
                    source_file=source_file,
                )
            )

    def _add_predicate(self, decl: DeclareDirective, source_file: str) -> None:
        """Add a predicate with conflict detection."""
        existing = self.predicates.get(decl.name)
        if existing is not None:
            if existing.arity != len(decl.signature):
                raise BuildManifestError(
                    f"Predicate '{decl.name}' declared with arity {len(decl.signature)} "
                    f"in {source_file} conflicts with arity {existing.arity} "
                    f"from {existing.source_file}"
                )
            return  # idempotent

        self.predicates[decl.name] = ManifestPredicate(
            name=decl.name,
            arity=len(decl.signature),
            signature=list(decl.signature),
            hebrew=decl.kwargs.get("hebrew", ""),
            english=decl.kwargs.get("english", ""),
            cwa=decl.kwargs.get("cwa", True),
            mandatory=decl.kwargs.get("mandatory", False),
            derived=decl.kwargs.get("derived", False),
            note=decl.kwargs.get("note"),
            safe_negation=decl.kwargs.get("safe_negation", False),
            source_file=source_file,
        )

    def _add_sort(self, sort_dir: SortDirective, source_file: str) -> None:
        """Add a sort with conflict detection."""
        existing = self.sorts.get(sort_dir.name)
        if existing is not None:
            if existing.domain != sort_dir.domain:
                raise BuildManifestError(
                    f"Sort '{sort_dir.name}' declared with domain '{sort_dir.domain}' "
                    f"in {source_file} conflicts with domain '{existing.domain}' "
                    f"from {existing.source_file}"
                )
            return  # idempotent

        self.sorts[sort_dir.name] = ManifestSort(
            name=sort_dir.name,
            domain=sort_dir.domain,
            description=sort_dir.description,
            source_file=source_file,
        )

    def _add_enum(self, enum_dir: EnumDirective, source_file: str) -> None:
        """Add enum values (merges values if enum already exists)."""
        existing = self.enums.get(enum_dir.name)
        if existing is not None:
            existing_set = set(existing.values)
            for val in enum_dir.values:
                if val not in existing_set:
                    existing.values.append(val)
            return

        self.enums[enum_dir.name] = ManifestEnum(
            name=enum_dir.name,
            values=list(enum_dir.values),
            source_file=source_file,
        )

    def _add_world(self, wd: WorldDefDirective, source_file: str) -> None:
        """Add a world definition with conflict detection."""
        existing = self.worlds.get(wd.name)
        if existing is not None:
            if existing.parents != wd.parents:
                raise BuildManifestError(
                    f"World '{wd.name}' declared with parents {wd.parents} "
                    f"in {source_file} conflicts with parents {existing.parents} "
                    f"from {existing.source_file}"
                )
            return  # idempotent

        self.worlds[wd.name] = ManifestWorld(
            name=wd.name,
            parents=list(wd.parents),
            era=wd.kwargs.get("era"),
            endorsement=wd.kwargs.get("endorsement", "default"),
            awareness=wd.kwargs.get("awareness", []),
            encoding_note=wd.kwargs.get("encoding_note"),
            source_file=source_file,
        )
