# xlog↔mistaber Bridge Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build `mistaber/xlog/` — a paradigm-neutral bridge that turns mistaber's grounded ASP atoms into typed, tensor-encoded xlog relations and decodes xlog results back, exposing xlog as an optional capability.

**Architecture:** A new `mistaber/xlog/` subpackage with focused single-responsibility modules: fact extraction, symbol interning, schema inference/override, a portable Arrow-IPC artifact, a pluggable runner seam, and result decoding. xlog is an optional dependency; every entry point degrades gracefully via a typed `XlogUnavailable` error.

**Tech Stack:** Python 3.10+, `pyarrow` (Arrow IPC, optional extra), `pyyaml` (already a dependency), `clingo` (already a dependency, for integration test only), `pytest`. Reuses `mistaber.engine.asp_pattern.parse_term`.

**Spec:** `docs/superpowers/specs/2026-05-17-xlog-mistaber-bridge-design.md`

---

## File Structure

| File | Responsibility |
|---|---|
| `mistaber/xlog/__init__.py` | Public API: `is_available`, `capability_report`, `build_artifact`, `get_runner`, `decode`, re-exported types |
| `mistaber/xlog/errors.py` | Exception hierarchy |
| `mistaber/xlog/capability.py` | xlog runtime detection (`pyxlog` import probe) |
| `mistaber/xlog/extract.py` | `GroundAtom` + `extract_atoms` (atom strings → structured facts) |
| `mistaber/xlog/symbols.py` | `SymbolTable` (bidirectional string↔int) |
| `mistaber/xlog/schema.py` | `ColumnType`, `RelationSchema`, inference, override load/apply |
| `mistaber/xlog/artifact.py` | `XlogArtifact`, relation encoding, Arrow-IPC save/load |
| `mistaber/xlog/runner.py` | `XlogProgram`, `XlogResult`, `XlogRunner` ABC, `SubprocessRunner`, `InProcessRunner`, `get_runner` |
| `mistaber/xlog/decode.py` | `decode` (xlog result columns → `GroundAtom`s) |
| `tests/xlog/*` | Unit + integration tests, mock worker script |

---

## Task 1: Package scaffold, errors, capability detection

**Files:**
- Create: `mistaber/xlog/__init__.py`
- Create: `mistaber/xlog/errors.py`
- Create: `mistaber/xlog/capability.py`
- Create: `tests/xlog/__init__.py`
- Create: `tests/xlog/test_capability.py`
- Modify: `pyproject.toml` (add `xlog` optional extra; add `pyarrow` to `dev`)

- [ ] **Step 1: Write the failing test**

`tests/xlog/test_capability.py`:
```python
"""Tests for xlog runtime capability detection."""

from mistaber.xlog import capability
from mistaber.xlog.errors import XlogUnavailable


def test_pyxlog_available_returns_bool():
    assert isinstance(capability.pyxlog_available(), bool)


def test_capability_report_has_expected_keys():
    report = capability.capability_report()
    assert set(report) == {"pyxlog_importable", "cuda_probe", "error"}
    assert isinstance(report["pyxlog_importable"], bool)


def test_xlog_unavailable_is_an_exception():
    assert issubclass(XlogUnavailable, Exception)
    with pytest.raises(XlogUnavailable):
        raise XlogUnavailable("no xlog")


import pytest  # noqa: E402
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/xlog/test_capability.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'mistaber.xlog'`

- [ ] **Step 3: Create the error hierarchy**

`mistaber/xlog/errors.py`:
```python
"""Exception hierarchy for the xlog bridge."""

from __future__ import annotations


class XlogBridgeError(Exception):
    """Base class for all xlog-bridge errors."""


class XlogUnavailable(XlogBridgeError):
    """The xlog runtime (pyxlog + CUDA) is not available in this environment."""


class SchemaError(XlogBridgeError):
    """Schema inference or a schema override is inconsistent."""


class ArtifactError(XlogBridgeError):
    """Building, serializing, or loading an artifact failed."""


class RunnerError(XlogBridgeError):
    """An xlog runner failed to execute a program."""
```

- [ ] **Step 4: Create capability detection**

`mistaber/xlog/capability.py`:
```python
"""Detect whether the optional xlog runtime is available.

xlog (pyxlog) only installs on Linux x86_64 with NVIDIA CUDA. The bridge core
works everywhere; only runner execution needs pyxlog. Detection is import-based
so the bridge never hard-imports pyxlog.
"""

from __future__ import annotations

from typing import Any, Dict


def pyxlog_available() -> bool:
    """Return True if the ``pyxlog`` module can be imported."""
    try:
        import pyxlog  # noqa: F401

        return True
    except Exception:
        return False


def capability_report() -> Dict[str, Any]:
    """Return a diagnostic dict describing xlog runtime availability."""
    report: Dict[str, Any] = {
        "pyxlog_importable": False,
        "cuda_probe": False,
        "error": None,
    }
    try:
        import pyxlog

        report["pyxlog_importable"] = True
        # A successful trivial compile confirms CUDA is reachable. Any failure
        # here means pyxlog imported but the GPU runtime is not usable.
        try:
            pyxlog.LogicProgram.compile("a(1).")
            report["cuda_probe"] = True
        except Exception as exc:  # pragma: no cover - depends on GPU host
            report["error"] = f"cuda probe failed: {exc}"
    except Exception as exc:
        report["error"] = str(exc)
    return report
```

- [ ] **Step 5: Create the package init**

`mistaber/xlog/__init__.py`:
```python
"""xlog bridge — optional GPU logic-programming capability for mistaber.

This subpackage is paradigm-neutral plumbing: it moves mistaber's grounded ASP
atoms into typed xlog relations and decodes results back. It does not contain
halachic semantics. See docs/superpowers/specs/2026-05-17-xlog-mistaber-bridge-design.md
"""

from __future__ import annotations

from mistaber.xlog.capability import capability_report, pyxlog_available
from mistaber.xlog.errors import (
    ArtifactError,
    RunnerError,
    SchemaError,
    XlogBridgeError,
    XlogUnavailable,
)


def is_available() -> bool:
    """Return True if the xlog runtime is importable."""
    return pyxlog_available()


__all__ = [
    "is_available",
    "capability_report",
    "XlogBridgeError",
    "XlogUnavailable",
    "SchemaError",
    "ArtifactError",
    "RunnerError",
]
```

Also create empty `tests/xlog/__init__.py` (zero bytes).

- [ ] **Step 6: Run test to verify it passes**

Run: `python -m pytest tests/xlog/test_capability.py -v`
Expected: PASS — 3 passed

- [ ] **Step 7: Add the optional dependency extra**

In `pyproject.toml`, under `[project.optional-dependencies]`, add a new extra and append `pyarrow` to `dev` so CI exercises the bridge core:
```toml
xlog = ["pyarrow>=14.0"]
```
Append `"pyarrow>=14.0"` to the existing `dev` list (so the bridge core is testable in CI).

- [ ] **Step 8: Commit**

```bash
git add mistaber/xlog/__init__.py mistaber/xlog/errors.py mistaber/xlog/capability.py tests/xlog/__init__.py tests/xlog/test_capability.py pyproject.toml
git commit -m "feat(xlog): scaffold bridge package with errors and capability detection"
```

---

## Task 2: Fact extraction

**Files:**
- Create: `mistaber/xlog/extract.py`
- Test: `tests/xlog/test_extract.py`

- [ ] **Step 1: Write the failing test**

`tests/xlog/test_extract.py`:
```python
"""Tests for grounded-atom extraction."""

import pytest

from mistaber.xlog.errors import XlogBridgeError
from mistaber.xlog.extract import GroundAtom, extract_atoms


def test_extracts_function_atom_with_symbol_args():
    atoms = extract_atoms(["safek(forbidden,base,achiila,f1,ctx_normal)"])
    assert atoms == [
        GroundAtom("safek", ("forbidden", "base", "achiila", "f1", "ctx_normal"))
    ]
    assert atoms[0].arity == 5


def test_extracts_integer_argument_as_int():
    atoms = extract_atoms(["volume(f1,60)"])
    assert atoms == [GroundAtom("volume", ("f1", 60))]
    assert isinstance(atoms[0].args[1], int)


def test_extracts_zero_arity_atom_as_constant():
    atoms = extract_atoms(["hefsed_condition_met"])
    assert atoms == [GroundAtom("hefsed_condition_met", ())]
    assert atoms[0].arity == 0


def test_nested_term_argument_is_canonicalized_to_string():
    atoms = extract_atoms(['makor(r1,gemara("beitza:3b"))'])
    assert atoms == [GroundAtom("makor", ("r1", 'gemara("beitza:3b")'))]


def test_blank_lines_are_skipped():
    assert extract_atoms(["", "  ", "world(base)"]) == [GroundAtom("world", ("base",))]


def test_non_ground_atom_is_rejected():
    with pytest.raises(XlogBridgeError):
        extract_atoms(["safek(X)"])
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/xlog/test_extract.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'mistaber.xlog.extract'`

- [ ] **Step 3: Implement extraction**

`mistaber/xlog/extract.py`:
```python
"""Extract grounded ASP atoms from a mistaber stable model.

Input is the list of atom strings returned by ``MistaberEngine.atoms()``.
Parsing reuses ``mistaber.engine.asp_pattern.parse_term`` so the bridge does
not carry its own ASP parser.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Union

from mistaber.engine.asp_pattern import Term, parse_term, term_to_source
from mistaber.xlog.errors import XlogBridgeError

ArgValue = Union[str, int]


@dataclass(frozen=True)
class GroundAtom:
    """A single grounded fact: a predicate name plus scalar arguments."""

    predicate: str
    args: tuple[ArgValue, ...]

    @property
    def arity(self) -> int:
        return len(self.args)


def _arg_value(term: Term) -> ArgValue:
    """Reduce a ground argument term to a scalar (int or interned-as string)."""
    if term.kind == "int":
        return int(term.value)  # type: ignore[arg-type]
    if term.kind == "const":
        return term.name
    if term.kind == "str":
        return str(term.value)
    if term.kind == "fun":
        # Compound terms (e.g. gemara("beitza:3b")) become a canonical string;
        # xlog columns are scalar, so the whole term is interned as one symbol.
        return term_to_source(term)
    raise XlogBridgeError(
        f"Non-ground argument of kind '{term.kind}' in extracted atom"
    )


def extract_atoms(atom_strings: Iterable[str]) -> list[GroundAtom]:
    """Parse atom strings from a stable model into structured ``GroundAtom``s."""
    atoms: list[GroundAtom] = []
    for raw in atom_strings:
        text = raw.strip()
        if not text:
            continue
        term = parse_term(text)
        if term.kind == "const":
            atoms.append(GroundAtom(predicate=term.name, args=()))
        elif term.kind == "fun":
            atoms.append(
                GroundAtom(
                    predicate=term.name,
                    args=tuple(_arg_value(a) for a in term.args),
                )
            )
        else:
            raise XlogBridgeError(
                f"Top-level atom must be a constant or function, "
                f"got '{term.kind}': {text}"
            )
    return atoms
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/xlog/test_extract.py -v`
Expected: PASS — 6 passed

- [ ] **Step 5: Commit**

```bash
git add mistaber/xlog/extract.py tests/xlog/test_extract.py
git commit -m "feat(xlog): extract grounded atoms from stable models"
```

---

## Task 3: Symbol table

**Files:**
- Create: `mistaber/xlog/symbols.py`
- Test: `tests/xlog/test_symbols.py`

- [ ] **Step 1: Write the failing test**

`tests/xlog/test_symbols.py`:
```python
"""Tests for the bidirectional symbol table."""

import pytest

from mistaber.xlog.symbols import SymbolTable


def test_intern_assigns_contiguous_ids():
    table = SymbolTable()
    assert table.intern("achiila") == 0
    assert table.intern("base") == 1
    assert table.intern("achiila") == 0  # idempotent
    assert len(table) == 2


def test_resolve_returns_original_string():
    table = SymbolTable()
    sid = table.intern("ctx_normal")
    assert table.resolve(sid) == "ctx_normal"


def test_resolve_unknown_id_raises():
    table = SymbolTable()
    with pytest.raises(KeyError):
        table.resolve(99)


def test_items_yields_id_string_pairs_in_order():
    table = SymbolTable()
    table.intern("a")
    table.intern("b")
    assert table.items() == [(0, "a"), (1, "b")]


def test_from_items_round_trips():
    table = SymbolTable()
    table.intern("x")
    table.intern("y")
    rebuilt = SymbolTable.from_items(table.items())
    assert rebuilt.items() == table.items()
    assert rebuilt.intern("x") == 0


def test_from_items_rejects_non_contiguous_ids():
    with pytest.raises(ValueError):
        SymbolTable.from_items([(0, "a"), (2, "c")])
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/xlog/test_symbols.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'mistaber.xlog.symbols'`

- [ ] **Step 3: Implement the symbol table**

`mistaber/xlog/symbols.py`:
```python
"""Bidirectional symbol table: symbolic constant <-> dense integer id.

xlog relations are typed integer columns. mistaber constants are symbolic, so
every symbolic value is interned to a dense id and resolved back on decode.
"""

from __future__ import annotations

from typing import Iterable


class SymbolTable:
    """Assigns contiguous integer ids to strings and resolves them back."""

    def __init__(self) -> None:
        self._to_id: dict[str, int] = {}
        self._to_str: list[str] = []

    def intern(self, text: str) -> int:
        """Return the id for ``text``, assigning a new contiguous id if needed."""
        existing = self._to_id.get(text)
        if existing is not None:
            return existing
        new_id = len(self._to_str)
        self._to_id[text] = new_id
        self._to_str.append(text)
        return new_id

    def resolve(self, symbol_id: int) -> str:
        """Return the string for ``symbol_id`` or raise ``KeyError``."""
        if symbol_id < 0 or symbol_id >= len(self._to_str):
            raise KeyError(f"Unknown symbol id: {symbol_id}")
        return self._to_str[symbol_id]

    def __len__(self) -> int:
        return len(self._to_str)

    def items(self) -> list[tuple[int, str]]:
        """Return ``(id, string)`` pairs ordered by id."""
        return list(enumerate(self._to_str))

    @classmethod
    def from_items(cls, items: Iterable[tuple[int, str]]) -> "SymbolTable":
        """Rebuild a table from ``(id, string)`` pairs (e.g. after loading)."""
        table = cls()
        for sid, text in sorted(items):
            if sid != len(table._to_str):
                raise ValueError(f"Non-contiguous symbol id {sid}")
            table._to_id[text] = sid
            table._to_str.append(text)
        return table
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/xlog/test_symbols.py -v`
Expected: PASS — 6 passed

- [ ] **Step 5: Commit**

```bash
git add mistaber/xlog/symbols.py tests/xlog/test_symbols.py
git commit -m "feat(xlog): add bidirectional symbol table"
```

---

## Task 4: Schema inference

**Files:**
- Create: `mistaber/xlog/schema.py`
- Test: `tests/xlog/test_schema.py`

- [ ] **Step 1: Write the failing test**

`tests/xlog/test_schema.py`:
```python
"""Tests for schema inference and overrides."""

import pytest

from mistaber.xlog.extract import GroundAtom
from mistaber.xlog.errors import SchemaError
from mistaber.xlog.schema import ColumnType, RelationSchema, infer_schema


def test_infers_symbol_columns():
    schema = infer_schema([GroundAtom("world", ("base",))])
    assert schema["world"] == RelationSchema(
        "world", (("c0", ColumnType.SYMBOL),)
    )


def test_infers_i64_column_when_all_values_integer():
    schema = infer_schema([GroundAtom("volume", ("f1", 60)), GroundAtom("volume", ("f2", 30))])
    assert schema["volume"].columns[1] == ("c1", ColumnType.I64)
    assert schema["volume"].columns[0] == ("c0", ColumnType.SYMBOL)


def test_infers_bool_column_when_all_values_true_false():
    schema = infer_schema([GroundAtom("flag", ("true",)), GroundAtom("flag", ("false",))])
    assert schema["flag"].columns[0] == ("c0", ColumnType.BOOL)


def test_conflicting_arity_raises():
    with pytest.raises(SchemaError):
        infer_schema([GroundAtom("p", ("a",)), GroundAtom("p", ("a", "b"))])
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/xlog/test_schema.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'mistaber.xlog.schema'`

- [ ] **Step 3: Implement inference**

`mistaber/xlog/schema.py`:
```python
"""Typed-schema inference and overrides for xlog relations.

mistaber's ASP predicates are untyped. xlog requires a typed schema. This
module derives one from the observed grounded atoms and refines it with an
optional YAML override file.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Iterable

import yaml

from mistaber.xlog.errors import SchemaError
from mistaber.xlog.extract import ArgValue, GroundAtom


class ColumnType(str, Enum):
    """The scalar column types ASP grounding can produce."""

    SYMBOL = "symbol"
    I64 = "i64"
    BOOL = "bool"


@dataclass(frozen=True)
class RelationSchema:
    """A predicate's typed columns."""

    predicate: str
    columns: tuple[tuple[str, ColumnType], ...]

    @property
    def arity(self) -> int:
        return len(self.columns)


def _infer_column_type(values: Iterable[ArgValue]) -> ColumnType:
    values = list(values)
    if values and all(isinstance(v, int) for v in values):
        return ColumnType.I64
    if values and all(v in ("true", "false") for v in values):
        return ColumnType.BOOL
    return ColumnType.SYMBOL


def infer_schema(atoms: list[GroundAtom]) -> dict[str, RelationSchema]:
    """Group atoms by predicate and infer a typed schema for each."""
    by_pred: dict[str, list[GroundAtom]] = {}
    for atom in atoms:
        by_pred.setdefault(atom.predicate, []).append(atom)

    schemas: dict[str, RelationSchema] = {}
    for pred, group in by_pred.items():
        arities = {a.arity for a in group}
        if len(arities) > 1:
            raise SchemaError(
                f"Predicate '{pred}' appears with multiple arities: {sorted(arities)}"
            )
        arity = arities.pop()
        columns = tuple(
            (f"c{i}", _infer_column_type(a.args[i] for a in group))
            for i in range(arity)
        )
        schemas[pred] = RelationSchema(predicate=pred, columns=columns)
    return schemas
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/xlog/test_schema.py -v`
Expected: PASS — 4 passed

- [ ] **Step 5: Commit**

```bash
git add mistaber/xlog/schema.py tests/xlog/test_schema.py
git commit -m "feat(xlog): infer typed relation schemas from grounded atoms"
```

---

## Task 5: Schema override

**Files:**
- Modify: `mistaber/xlog/schema.py` (append override loading + application)
- Test: `tests/xlog/test_schema.py` (append override tests)

- [ ] **Step 1: Write the failing test**

Append to `tests/xlog/test_schema.py`:
```python
from mistaber.xlog.schema import SchemaOverride, apply_override, load_override


def test_load_override_missing_file_returns_empty(tmp_path):
    override = load_override(tmp_path / "absent.yaml")
    assert override == SchemaOverride(export=(), predicates={})


def test_load_override_parses_columns_and_types(tmp_path):
    path = tmp_path / "xlog_schema.yaml"
    path.write_text(
        "export: [volume]\n"
        "predicates:\n"
        "  volume:\n"
        "    columns: [food, ml]\n"
        "    types: [symbol, i64]\n",
        encoding="utf-8",
    )
    override = load_override(path)
    assert override.export == ("volume",)
    assert override.predicates["volume"].columns == (
        ("food", ColumnType.SYMBOL),
        ("ml", ColumnType.I64),
    )


def test_load_override_column_type_length_mismatch_raises(tmp_path):
    path = tmp_path / "xlog_schema.yaml"
    path.write_text(
        "predicates:\n  p:\n    columns: [a, b]\n    types: [symbol]\n",
        encoding="utf-8",
    )
    with pytest.raises(SchemaError):
        load_override(path)


def test_apply_override_filters_by_allowlist():
    inferred = {
        "volume": RelationSchema("volume", (("c0", ColumnType.SYMBOL),)),
        "noise": RelationSchema("noise", (("c0", ColumnType.SYMBOL),)),
    }
    override = SchemaOverride(export=("volume",), predicates={})
    result = apply_override(inferred, override)
    assert set(result) == {"volume"}


def test_apply_override_replaces_column_names_and_types():
    inferred = {"volume": RelationSchema("volume", (("c0", ColumnType.SYMBOL), ("c1", ColumnType.SYMBOL)))}
    override = SchemaOverride(
        export=(),
        predicates={"volume": RelationSchema("volume", (("food", ColumnType.SYMBOL), ("ml", ColumnType.I64)))},
    )
    result = apply_override(inferred, override)
    assert result["volume"].columns == (("food", ColumnType.SYMBOL), ("ml", ColumnType.I64))


def test_apply_override_arity_mismatch_raises():
    inferred = {"p": RelationSchema("p", (("c0", ColumnType.SYMBOL),))}
    override = SchemaOverride(
        export=(),
        predicates={"p": RelationSchema("p", (("a", ColumnType.SYMBOL), ("b", ColumnType.SYMBOL)))},
    )
    with pytest.raises(SchemaError):
        apply_override(inferred, override)


def test_apply_override_unknown_export_predicate_raises():
    inferred = {"p": RelationSchema("p", (("c0", ColumnType.SYMBOL),))}
    override = SchemaOverride(export=("missing",), predicates={})
    with pytest.raises(SchemaError):
        apply_override(inferred, override)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/xlog/test_schema.py -v`
Expected: FAIL — `ImportError: cannot import name 'SchemaOverride'`

- [ ] **Step 3: Implement override loading and application**

Append to `mistaber/xlog/schema.py`:
```python
@dataclass(frozen=True)
class SchemaOverride:
    """User-supplied schema refinement loaded from ``xlog_schema.yaml``."""

    export: tuple[str, ...]  # predicate allowlist; empty => export all
    predicates: dict[str, RelationSchema]


def load_override(path: Path) -> SchemaOverride:
    """Load a schema override file. A missing file yields an empty override."""
    if not path.exists():
        return SchemaOverride(export=(), predicates={})

    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    export = tuple(data.get("export") or [])

    predicates: dict[str, RelationSchema] = {}
    for pred, spec in (data.get("predicates") or {}).items():
        cols = spec.get("columns") or []
        types = spec.get("types") or []
        if len(cols) != len(types):
            raise SchemaError(
                f"Override for '{pred}': columns ({len(cols)}) and "
                f"types ({len(types)}) differ in length"
            )
        try:
            columns = tuple(
                (str(name), ColumnType(str(t))) for name, t in zip(cols, types)
            )
        except ValueError as exc:
            raise SchemaError(f"Override for '{pred}': {exc}") from exc
        predicates[pred] = RelationSchema(predicate=pred, columns=columns)

    return SchemaOverride(export=export, predicates=predicates)


def apply_override(
    inferred: dict[str, RelationSchema], override: SchemaOverride
) -> dict[str, RelationSchema]:
    """Filter by allowlist and replace per-predicate schemas from the override."""
    if override.export:
        missing = set(override.export) - set(inferred)
        if missing:
            raise SchemaError(
                f"Override export lists unknown predicates: {sorted(missing)}"
            )
        selected = {p: s for p, s in inferred.items() if p in override.export}
    else:
        selected = dict(inferred)

    result: dict[str, RelationSchema] = {}
    for pred, schema in selected.items():
        ov = override.predicates.get(pred)
        if ov is None:
            result[pred] = schema
            continue
        if ov.arity != schema.arity:
            raise SchemaError(
                f"Override for '{pred}' has arity {ov.arity}, "
                f"inferred arity is {schema.arity}"
            )
        result[pred] = ov
    return result
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/xlog/test_schema.py -v`
Expected: PASS — 11 passed

- [ ] **Step 5: Commit**

```bash
git add mistaber/xlog/schema.py tests/xlog/test_schema.py
git commit -m "feat(xlog): load and apply YAML schema overrides"
```

---

## Task 6: Artifact data model and relation encoding

**Files:**
- Create: `mistaber/xlog/artifact.py`
- Test: `tests/xlog/test_artifact.py`

- [ ] **Step 1: Write the failing test**

`tests/xlog/test_artifact.py`:
```python
"""Tests for the xlog artifact: encoding and serialization."""

import pytest

from mistaber.xlog.artifact import XlogArtifact, encode_relations
from mistaber.xlog.errors import ArtifactError
from mistaber.xlog.extract import GroundAtom
from mistaber.xlog.schema import ColumnType, RelationSchema
from mistaber.xlog.symbols import SymbolTable


def _world_schema():
    return {"world": RelationSchema("world", (("name", ColumnType.SYMBOL),))}


def test_encode_relations_interns_symbol_values():
    symbols = SymbolTable()
    rels = encode_relations(
        [GroundAtom("world", ("base",)), GroundAtom("world", ("rema",))],
        _world_schema(),
        symbols,
    )
    assert rels["world"]["name"] == [symbols.intern("base"), symbols.intern("rema")]


def test_encode_relations_keeps_i64_values():
    symbols = SymbolTable()
    schema = {"volume": RelationSchema("volume", (("food", ColumnType.SYMBOL), ("ml", ColumnType.I64)))}
    rels = encode_relations([GroundAtom("volume", ("f1", 60))], schema, symbols)
    assert rels["volume"]["ml"] == [60]


def test_encode_relations_maps_bool_to_int():
    symbols = SymbolTable()
    schema = {"flag": RelationSchema("flag", (("on", ColumnType.BOOL),))}
    rels = encode_relations(
        [GroundAtom("flag", ("true",)), GroundAtom("flag", ("false",))], schema, symbols
    )
    assert rels["flag"]["on"] == [1, 0]


def test_encode_relations_skips_unselected_predicates():
    symbols = SymbolTable()
    rels = encode_relations(
        [GroundAtom("world", ("base",)), GroundAtom("noise", ("x",))],
        _world_schema(),
        symbols,
    )
    assert set(rels) == {"world"}


def test_encode_relations_rejects_non_int_for_i64():
    symbols = SymbolTable()
    schema = {"volume": RelationSchema("volume", (("ml", ColumnType.I64),))}
    with pytest.raises(ArtifactError):
        encode_relations([GroundAtom("volume", ("not_a_number",))], schema, symbols)


def test_artifact_holds_its_parts():
    symbols = SymbolTable()
    artifact = XlogArtifact(
        schemas=_world_schema(),
        relations={"world": {"name": [0]}},
        symbol_table=symbols,
        provenance={"world": "base"},
    )
    assert artifact.provenance["world"] == "base"
    assert artifact.schemas["world"].arity == 1
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/xlog/test_artifact.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'mistaber.xlog.artifact'`

- [ ] **Step 3: Implement the data model and encoding**

`mistaber/xlog/artifact.py`:
```python
"""The xlog artifact: a portable, typed, integer-encoded relation set.

An artifact is the unit handed to a runner. Its core (this section) is pure
Python; serialization (added later) uses Arrow IPC.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from mistaber.xlog.errors import ArtifactError
from mistaber.xlog.extract import ArgValue, GroundAtom
from mistaber.xlog.schema import ColumnType, RelationSchema
from mistaber.xlog.symbols import SymbolTable

MANIFEST_VERSION = 1


@dataclass
class XlogArtifact:
    """A typed, integer-encoded set of relations plus its symbol table."""

    schemas: dict[str, RelationSchema]
    relations: dict[str, dict[str, list[int]]]
    symbol_table: SymbolTable
    provenance: dict[str, Any] = field(default_factory=dict)


def _encode_value(
    value: ArgValue, ctype: ColumnType, symbols: SymbolTable
) -> int:
    """Encode one argument value to the integer xlog uses for that column."""
    if ctype is ColumnType.SYMBOL:
        return symbols.intern(str(value))
    if ctype is ColumnType.I64:
        if not isinstance(value, int):
            raise ArtifactError(
                f"Expected an integer for an i64 column, got {value!r}"
            )
        return value
    if ctype is ColumnType.BOOL:
        if value not in ("true", "false"):
            raise ArtifactError(
                f"Expected 'true'/'false' for a bool column, got {value!r}"
            )
        return 1 if value == "true" else 0
    raise ArtifactError(f"Unknown column type: {ctype!r}")


def encode_relations(
    atoms: list[GroundAtom],
    schemas: dict[str, RelationSchema],
    symbols: SymbolTable,
) -> dict[str, dict[str, list[int]]]:
    """Encode atoms into integer columns. Atoms not in ``schemas`` are skipped."""
    relations: dict[str, dict[str, list[int]]] = {
        pred: {name: [] for name, _ in schema.columns}
        for pred, schema in schemas.items()
    }
    for atom in atoms:
        schema = schemas.get(atom.predicate)
        if schema is None:
            continue
        if atom.arity != schema.arity:
            raise ArtifactError(
                f"Atom '{atom.predicate}' has arity {atom.arity}, "
                f"schema expects {schema.arity}"
            )
        for (name, ctype), value in zip(schema.columns, atom.args):
            relations[atom.predicate][name].append(
                _encode_value(value, ctype, symbols)
            )
    return relations
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/xlog/test_artifact.py -v`
Expected: PASS — 6 passed

- [ ] **Step 5: Commit**

```bash
git add mistaber/xlog/artifact.py tests/xlog/test_artifact.py
git commit -m "feat(xlog): add artifact data model and relation encoding"
```

---

## Task 7: Artifact serialization (Arrow IPC)

**Files:**
- Modify: `mistaber/xlog/artifact.py` (append `save` / `load`)
- Test: `tests/xlog/test_artifact.py` (append round-trip tests)

- [ ] **Step 1: Write the failing test**

Append to `tests/xlog/test_artifact.py`:
```python
from mistaber.xlog.artifact import load_artifact, save_artifact


def _sample_artifact():
    symbols = SymbolTable()
    schemas = {
        "volume": RelationSchema("volume", (("food", ColumnType.SYMBOL), ("ml", ColumnType.I64))),
    }
    relations = encode_relations(
        [GroundAtom("volume", ("f1", 60)), GroundAtom("volume", ("f2", 30))],
        schemas,
        symbols,
    )
    return XlogArtifact(
        schemas=schemas,
        relations=relations,
        symbol_table=symbols,
        provenance={"world": "base", "mistaber_version": "0.4.0"},
    )


def test_artifact_round_trips_through_disk(tmp_path):
    original = _sample_artifact()
    save_artifact(original, tmp_path / "artifact")
    loaded = load_artifact(tmp_path / "artifact")

    assert loaded.schemas == original.schemas
    assert loaded.relations == original.relations
    assert loaded.symbol_table.items() == original.symbol_table.items()
    assert loaded.provenance == original.provenance


def test_saved_artifact_has_expected_files(tmp_path):
    save_artifact(_sample_artifact(), tmp_path / "artifact")
    names = {p.name for p in (tmp_path / "artifact").iterdir()}
    assert "manifest.json" in names
    assert "symbols.arrow" in names
    assert "rel_volume.arrow" in names


def test_load_artifact_rejects_unknown_manifest_version(tmp_path):
    import json

    save_artifact(_sample_artifact(), tmp_path / "artifact")
    manifest_path = tmp_path / "artifact" / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["manifest_version"] = 999
    manifest_path.write_text(json.dumps(manifest))
    with pytest.raises(ArtifactError):
        load_artifact(tmp_path / "artifact")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/xlog/test_artifact.py -v`
Expected: FAIL — `ImportError: cannot import name 'save_artifact'`

- [ ] **Step 3: Implement serialization**

Append to `mistaber/xlog/artifact.py`:
```python
import json
from pathlib import Path

import pyarrow as pa
from pyarrow import ipc


def _write_ipc(table: "pa.Table", path: Path) -> None:
    with ipc.new_file(path, table.schema) as writer:
        writer.write_table(table)


def _read_ipc(path: Path) -> "pa.Table":
    with ipc.open_file(path) as reader:
        return reader.read_all()


def save_artifact(artifact: XlogArtifact, path: Path | str) -> Path:
    """Serialize an artifact to a directory of Arrow IPC files + manifest."""
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)

    manifest = {
        "manifest_version": MANIFEST_VERSION,
        "provenance": artifact.provenance,
        "schemas": {
            pred: [[name, ctype.value] for name, ctype in schema.columns]
            for pred, schema in artifact.schemas.items()
        },
        "symbol_count": len(artifact.symbol_table),
    }
    (path / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8"
    )

    items = artifact.symbol_table.items()
    ids = [sid for sid, _ in items]
    texts = [text for _, text in items]
    sym_table = pa.table(
        {"id": pa.array(ids, pa.int64()), "text": pa.array(texts, pa.string())}
    )
    _write_ipc(sym_table, path / "symbols.arrow")

    for pred, schema in artifact.schemas.items():
        cols = artifact.relations.get(pred, {})
        arrays = {
            name: pa.array(cols.get(name, []), pa.int64())
            for name, _ in schema.columns
        }
        _write_ipc(pa.table(arrays), path / f"rel_{pred}.arrow")

    return path


def load_artifact(path: Path | str) -> XlogArtifact:
    """Load an artifact previously written by ``save_artifact``."""
    path = Path(path)
    manifest_path = path / "manifest.json"
    if not manifest_path.exists():
        raise ArtifactError(f"No manifest.json found in {path}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    version = manifest.get("manifest_version")
    if version != MANIFEST_VERSION:
        raise ArtifactError(
            f"Unsupported manifest_version {version!r} "
            f"(this build supports {MANIFEST_VERSION})"
        )

    schemas: dict[str, RelationSchema] = {}
    for pred, cols in manifest["schemas"].items():
        schemas[pred] = RelationSchema(
            predicate=pred,
            columns=tuple((name, ColumnType(t)) for name, t in cols),
        )

    sym_table = _read_ipc(path / "symbols.arrow")
    items = list(
        zip(sym_table.column("id").to_pylist(), sym_table.column("text").to_pylist())
    )
    symbol_table = SymbolTable.from_items(items)

    relations: dict[str, dict[str, list[int]]] = {}
    for pred, schema in schemas.items():
        rel_table = _read_ipc(path / f"rel_{pred}.arrow")
        relations[pred] = {
            name: rel_table.column(name).to_pylist() for name, _ in schema.columns
        }

    return XlogArtifact(
        schemas=schemas,
        relations=relations,
        symbol_table=symbol_table,
        provenance=manifest.get("provenance", {}),
    )
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/xlog/test_artifact.py -v`
Expected: PASS — 9 passed

- [ ] **Step 5: Commit**

```bash
git add mistaber/xlog/artifact.py tests/xlog/test_artifact.py
git commit -m "feat(xlog): serialize artifacts to Arrow IPC"
```

---

## Task 8: Runner types and abstract base

**Files:**
- Create: `mistaber/xlog/runner.py`
- Test: `tests/xlog/test_runner.py`

- [ ] **Step 1: Write the failing test**

`tests/xlog/test_runner.py`:
```python
"""Tests for the runner seam."""

import pytest

from mistaber.xlog.runner import (
    ResultRelation,
    XlogProgram,
    XlogResult,
    XlogRunner,
)
from mistaber.xlog.schema import ColumnType, RelationSchema


def test_xlog_program_derives_output_relations_from_schemas():
    schema = RelationSchema("derived", (("c0", ColumnType.SYMBOL),))
    program = XlogProgram(
        source="derived(X) :- world(X).",
        backend="logic",
        input_relations=("world",),
        output_schemas={"derived": schema},
    )
    assert program.output_relations == ("derived",)


def test_xlog_program_rejects_unknown_backend():
    with pytest.raises(ValueError):
        XlogProgram(
            source="a(1).",
            backend="quantum",
            input_relations=(),
            output_schemas={},
        )


def test_result_relation_reports_row_count():
    rel = ResultRelation(
        columns=(("c0", ColumnType.SYMBOL),),
        int_columns={"c0": [1, 2, 3]},
    )
    assert rel.num_rows == 3


def test_xlog_runner_is_abstract():
    with pytest.raises(TypeError):
        XlogRunner()  # type: ignore[abstract]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/xlog/test_runner.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'mistaber.xlog.runner'`

- [ ] **Step 3: Implement runner types and base**

`mistaber/xlog/runner.py`:
```python
"""The runner seam: an abstract executor plus concrete runners.

A runner takes an artifact and a backend-specific xlog program and returns
typed result relations. The artifact and program are produced elsewhere; the
runner only executes.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from mistaber.xlog.artifact import XlogArtifact
from mistaber.xlog.schema import ColumnType, RelationSchema

VALID_BACKENDS = ("logic", "prob", "solve")


@dataclass(frozen=True)
class XlogProgram:
    """A backend-specific xlog program supplied by a capability sub-project."""

    source: str
    backend: str
    input_relations: tuple[str, ...]
    output_schemas: dict[str, RelationSchema]

    def __post_init__(self) -> None:
        if self.backend not in VALID_BACKENDS:
            raise ValueError(
                f"Unknown backend {self.backend!r}; expected one of {VALID_BACKENDS}"
            )

    @property
    def output_relations(self) -> tuple[str, ...]:
        return tuple(self.output_schemas)


@dataclass(frozen=True)
class ResultRelation:
    """One result relation: typed columns plus integer-encoded data."""

    columns: tuple[tuple[str, ColumnType], ...]
    int_columns: dict[str, list[int]]

    @property
    def num_rows(self) -> int:
        for values in self.int_columns.values():
            return len(values)
        return 0


@dataclass(frozen=True)
class XlogResult:
    """The result of running a program: result relations plus metadata."""

    relations: dict[str, ResultRelation]
    metadata: dict[str, Any] = field(default_factory=dict)


class XlogRunner(ABC):
    """Abstract executor of an xlog program against an artifact."""

    @abstractmethod
    def run(self, artifact: XlogArtifact, program: XlogProgram) -> XlogResult:
        """Execute ``program`` against ``artifact`` and return result relations."""
        raise NotImplementedError
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/xlog/test_runner.py -v`
Expected: PASS — 4 passed

- [ ] **Step 5: Commit**

```bash
git add mistaber/xlog/runner.py tests/xlog/test_runner.py
git commit -m "feat(xlog): add runner seam types and abstract base"
```

---

## Task 9: SubprocessRunner

**Files:**
- Modify: `mistaber/xlog/runner.py` (append `SubprocessRunner`)
- Create: `tests/xlog/_mock_worker.py`
- Test: `tests/xlog/test_runner.py` (append SubprocessRunner tests)

The worker contract: the runner invokes `<worker_cmd> --artifact <dir> --program <file.json> --out <dir>`. The program file is JSON: `{source, backend, input_relations, output_schemas}`. The worker writes result Arrow files `<out>/rel_<name>.arrow` and `<out>/result.json` (`{metadata: {...}}`). The runner reads them back.

- [ ] **Step 1: Write the mock worker**

`tests/xlog/_mock_worker.py`:
```python
"""A mock xlog worker for SubprocessRunner tests.

It ignores the program logic and echoes a fixed result: a relation named
``derived`` with one symbol column whose single row is symbol id 0.
"""

import argparse
import json
from pathlib import Path

import pyarrow as pa
from pyarrow import ipc


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact", required=True)
    parser.add_argument("--program", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    table = pa.table({"c0": pa.array([0], pa.int64())})
    with ipc.new_file(out / "rel_derived.arrow", table.schema) as writer:
        writer.write_table(table)

    program = json.loads(Path(args.program).read_text(encoding="utf-8"))
    (out / "result.json").write_text(
        json.dumps({"metadata": {"backend": program["backend"], "mock": True}}),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Write the failing test**

Append to `tests/xlog/test_runner.py`:
```python
import sys
from pathlib import Path

from mistaber.xlog.artifact import XlogArtifact, save_artifact
from mistaber.xlog.runner import SubprocessRunner
from mistaber.xlog.symbols import SymbolTable


def _artifact_with_world():
    symbols = SymbolTable()
    symbols.intern("base")
    return XlogArtifact(
        schemas={"world": RelationSchema("world", (("c0", ColumnType.SYMBOL),))},
        relations={"world": {"c0": [0]}},
        symbol_table=symbols,
        provenance={},
    )


def test_subprocess_runner_executes_worker_and_reads_result(tmp_path):
    worker = Path(__file__).parent / "_mock_worker.py"
    runner = SubprocessRunner(worker_cmd=[sys.executable, str(worker)], work_dir=tmp_path)
    program = XlogProgram(
        source="derived(X) :- world(X).",
        backend="logic",
        input_relations=("world",),
        output_schemas={"derived": RelationSchema("derived", (("c0", ColumnType.SYMBOL),))},
    )
    result = runner.run(_artifact_with_world(), program)
    assert "derived" in result.relations
    assert result.relations["derived"].int_columns["c0"] == [0]
    assert result.metadata["mock"] is True


def test_subprocess_runner_raises_on_worker_failure(tmp_path):
    runner = SubprocessRunner(
        worker_cmd=[sys.executable, "-c", "import sys; sys.exit(3)"],
        work_dir=tmp_path,
    )
    program = XlogProgram(
        source="a(1).",
        backend="logic",
        input_relations=(),
        output_schemas={},
    )
    with pytest.raises(RunnerError):
        runner.run(_artifact_with_world(), program)
```

Add `from mistaber.xlog.errors import RunnerError` to the imports at the top of the test file.

- [ ] **Step 3: Run test to verify it fails**

Run: `python -m pytest tests/xlog/test_runner.py -v`
Expected: FAIL — `ImportError: cannot import name 'SubprocessRunner'`

- [ ] **Step 4: Implement SubprocessRunner**

Append to `mistaber/xlog/runner.py`:
```python
import json
import subprocess
import tempfile
from pathlib import Path

from pyarrow import ipc

from mistaber.xlog.artifact import save_artifact
from mistaber.xlog.errors import RunnerError


class SubprocessRunner(XlogRunner):
    """Run an xlog program via an external worker process.

    The worker command is configuration, not hard-coded — the same runner works
    whether the worker is a local script, a container entrypoint, or an SSH
    wrapper. Communication is entirely through files in a work directory.
    """

    def __init__(
        self,
        worker_cmd: list[str],
        work_dir: Path | str | None = None,
        timeout: float | None = None,
    ) -> None:
        self.worker_cmd = list(worker_cmd)
        self.work_dir = Path(work_dir) if work_dir is not None else None
        self.timeout = timeout

    def run(self, artifact: XlogArtifact, program: XlogProgram) -> XlogResult:
        base = (
            Path(tempfile.mkdtemp(dir=self.work_dir))
            if self.work_dir is not None
            else Path(tempfile.mkdtemp())
        )
        artifact_dir = base / "artifact"
        out_dir = base / "out"
        program_file = base / "program.json"

        save_artifact(artifact, artifact_dir)
        program_file.write_text(
            json.dumps(
                {
                    "source": program.source,
                    "backend": program.backend,
                    "input_relations": list(program.input_relations),
                    "output_schemas": {
                        pred: [[n, t.value] for n, t in s.columns]
                        for pred, s in program.output_schemas.items()
                    },
                }
            ),
            encoding="utf-8",
        )

        cmd = self.worker_cmd + [
            "--artifact", str(artifact_dir),
            "--program", str(program_file),
            "--out", str(out_dir),
        ]
        completed = subprocess.run(
            cmd, capture_output=True, text=True, timeout=self.timeout
        )
        if completed.returncode != 0:
            raise RunnerError(
                f"xlog worker exited with code {completed.returncode}: "
                f"{completed.stderr.strip()}"
            )

        return _read_result(out_dir, program)


def _read_result(out_dir: Path, program: XlogProgram) -> XlogResult:
    """Read worker output files into an ``XlogResult``."""
    relations: dict[str, ResultRelation] = {}
    for pred, schema in program.output_schemas.items():
        rel_path = out_dir / f"rel_{pred}.arrow"
        if not rel_path.exists():
            raise RunnerError(f"Worker did not produce result relation '{pred}'")
        with ipc.open_file(rel_path) as reader:
            table = reader.read_all()
        relations[pred] = ResultRelation(
            columns=schema.columns,
            int_columns={
                name: table.column(name).to_pylist() for name, _ in schema.columns
            },
        )

    metadata: dict[str, Any] = {}
    result_json = out_dir / "result.json"
    if result_json.exists():
        metadata = json.loads(result_json.read_text(encoding="utf-8")).get(
            "metadata", {}
        )
    return XlogResult(relations=relations, metadata=metadata)
```

- [ ] **Step 5: Run test to verify it passes**

Run: `python -m pytest tests/xlog/test_runner.py -v`
Expected: PASS — 6 passed

- [ ] **Step 6: Commit**

```bash
git add mistaber/xlog/runner.py tests/xlog/_mock_worker.py tests/xlog/test_runner.py
git commit -m "feat(xlog): add file-based SubprocessRunner"
```

---

## Task 10: InProcessRunner and runner selection

`InProcessRunner` supports only the `logic` (Datalog) backend — the one fully covered by `pyxlog.LogicProgram`. The `prob` and `solve` backends are deferred to capability sub-projects 1 and 3, which know their own pyxlog entry points. `InProcessRunner.run` raises `XlogUnavailable` if pyxlog is missing and `RunnerError` for a non-logic backend.

**Files:**
- Modify: `mistaber/xlog/runner.py` (append `InProcessRunner`, `get_runner`)
- Test: `tests/xlog/test_runner.py` (append tests)

- [ ] **Step 1: Write the failing test**

Append to `tests/xlog/test_runner.py`:
```python
from mistaber.xlog import capability
from mistaber.xlog.errors import XlogUnavailable
from mistaber.xlog.runner import InProcessRunner, get_runner

XLOG_AVAILABLE = capability.pyxlog_available()


def test_get_runner_returns_subprocess_when_cmd_configured(tmp_path, monkeypatch):
    monkeypatch.setenv("MISTABER_XLOG_WORKER", f"{sys.executable} /tmp/x")
    runner = get_runner()
    assert isinstance(runner, SubprocessRunner)


def test_get_runner_raises_when_nothing_available(monkeypatch):
    monkeypatch.delenv("MISTABER_XLOG_WORKER", raising=False)
    monkeypatch.setattr(capability, "pyxlog_available", lambda: False)
    with pytest.raises(XlogUnavailable):
        get_runner()


def test_inprocess_runner_rejects_non_logic_backend(monkeypatch):
    monkeypatch.setattr(capability, "pyxlog_available", lambda: True)
    runner = InProcessRunner()
    program = XlogProgram(
        source="a(1).", backend="prob", input_relations=(), output_schemas={}
    )
    with pytest.raises(RunnerError):
        runner.run(_artifact_with_world(), program)


def test_inprocess_runner_raises_when_pyxlog_missing(monkeypatch):
    monkeypatch.setattr(capability, "pyxlog_available", lambda: False)
    runner = InProcessRunner()
    program = XlogProgram(
        source="a(1).", backend="logic", input_relations=(), output_schemas={}
    )
    with pytest.raises(XlogUnavailable):
        runner.run(_artifact_with_world(), program)


@pytest.mark.skipif(not XLOG_AVAILABLE, reason="pyxlog not installed")
def test_inprocess_runner_evaluates_logic_program(tmp_path):
    runner = InProcessRunner()
    program = XlogProgram(
        source="world(symbol). derived(X) :- world(X).",
        backend="logic",
        input_relations=("world",),
        output_schemas={"derived": RelationSchema("derived", (("c0", ColumnType.SYMBOL),))},
    )
    result = runner.run(_artifact_with_world(), program)
    assert result.relations["derived"].int_columns["c0"] == [0]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/xlog/test_runner.py -v`
Expected: FAIL — `ImportError: cannot import name 'InProcessRunner'`

- [ ] **Step 3: Implement InProcessRunner and get_runner**

Append to `mistaber/xlog/runner.py`:
```python
import os
import shlex

from mistaber.xlog import capability
from mistaber.xlog.errors import XlogUnavailable


class InProcessRunner(XlogRunner):
    """Run a ``logic``-backend program directly via pyxlog in this process.

    Requires pyxlog + CUDA. The ``prob`` and ``solve`` backends are out of scope
    here — capability sub-projects own those entry points.
    """

    def __init__(self, device: int = 0, memory_mb: int = 32768) -> None:
        self.device = device
        self.memory_mb = memory_mb

    def run(self, artifact: XlogArtifact, program: XlogProgram) -> XlogResult:
        if not capability.pyxlog_available():
            raise XlogUnavailable(
                "InProcessRunner requires pyxlog (Linux x86_64 + CUDA). "
                "Configure MISTABER_XLOG_WORKER to use a SubprocessRunner instead."
            )
        if program.backend != "logic":
            raise RunnerError(
                f"InProcessRunner supports only the 'logic' backend, "
                f"got {program.backend!r}"
            )

        import numpy as np
        import pyxlog

        compiled = pyxlog.LogicProgram.compile(
            program.source, device=self.device, memory_mb=self.memory_mb
        )
        session = compiled.session()
        try:
            for name in program.input_relations:
                schema = artifact.schemas[name]
                cols = artifact.relations.get(name, {})
                columns = [
                    np.asarray(cols.get(col, []), dtype=np.int64)
                    for col, _ in schema.columns
                ]
                session.put_relation(name, columns)

            eval_result = session.evaluate()
        finally:
            session.clear_relations()

        relations: dict[str, ResultRelation] = {}
        for query in eval_result.queries:
            schema = program.output_schemas.get(query.relation_name)
            if schema is None:
                continue
            int_columns: dict[str, list[int]] = {}
            for (col_name, _ctype), tensor in zip(schema.columns, query.tensors):
                int_columns[col_name] = (
                    np.from_dlpack(tensor).astype(np.int64).tolist()
                )
            relations[query.relation_name] = ResultRelation(
                columns=schema.columns, int_columns=int_columns
            )

        return XlogResult(relations=relations, metadata={"runner": "in_process"})


def get_runner() -> XlogRunner:
    """Select a runner: an env-configured SubprocessRunner, else InProcessRunner.

    Set ``MISTABER_XLOG_WORKER`` to a worker command line to force the
    subprocess path. Raises ``XlogUnavailable`` if no runner can be built.
    """
    worker_env = os.environ.get("MISTABER_XLOG_WORKER")
    if worker_env:
        return SubprocessRunner(worker_cmd=shlex.split(worker_env))
    if capability.pyxlog_available():
        return InProcessRunner()
    raise XlogUnavailable(
        "No xlog runner available: pyxlog is not importable and "
        "MISTABER_XLOG_WORKER is not set."
    )
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/xlog/test_runner.py -v`
Expected: PASS — 10 passed (1 skipped if pyxlog absent)

- [ ] **Step 5: Commit**

```bash
git add mistaber/xlog/runner.py tests/xlog/test_runner.py
git commit -m "feat(xlog): add InProcessRunner and runner selection"
```

---

## Task 11: Result decoding

**Files:**
- Create: `mistaber/xlog/decode.py`
- Test: `tests/xlog/test_decode.py`

- [ ] **Step 1: Write the failing test**

`tests/xlog/test_decode.py`:
```python
"""Tests for decoding xlog results back into mistaber atoms."""

from mistaber.xlog.decode import decode
from mistaber.xlog.extract import GroundAtom
from mistaber.xlog.runner import ResultRelation, XlogResult
from mistaber.xlog.schema import ColumnType
from mistaber.xlog.symbols import SymbolTable


def _symbols():
    table = SymbolTable()
    table.intern("base")
    table.intern("rema")
    return table


def test_decode_resolves_symbol_columns():
    result = XlogResult(
        relations={
            "world": ResultRelation(
                columns=(("c0", ColumnType.SYMBOL),),
                int_columns={"c0": [0, 1]},
            )
        }
    )
    decoded = decode(result, _symbols())
    assert decoded["world"] == [
        GroundAtom("world", ("base",)),
        GroundAtom("world", ("rema",)),
    ]


def test_decode_keeps_i64_and_maps_bool():
    result = XlogResult(
        relations={
            "row": ResultRelation(
                columns=(("food", ColumnType.SYMBOL), ("ml", ColumnType.I64), ("on", ColumnType.BOOL)),
                int_columns={"food": [0], "ml": [60], "on": [1]},
            )
        }
    )
    decoded = decode(result, _symbols())
    assert decoded["row"] == [GroundAtom("row", ("base", 60, "true"))]


def test_decode_empty_relation_yields_empty_list():
    result = XlogResult(
        relations={
            "world": ResultRelation(columns=(("c0", ColumnType.SYMBOL),), int_columns={"c0": []})
        }
    )
    assert decode(result, _symbols())["world"] == []
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/xlog/test_decode.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'mistaber.xlog.decode'`

- [ ] **Step 3: Implement decoding**

`mistaber/xlog/decode.py`:
```python
"""Decode xlog result relations back into mistaber ``GroundAtom``s.

Datalog evaluation never invents new constants, so every symbol id in a result
resolves against the symbol table of the artifact that produced it.
"""

from __future__ import annotations

from mistaber.xlog.extract import ArgValue, GroundAtom
from mistaber.xlog.runner import XlogResult
from mistaber.xlog.schema import ColumnType
from mistaber.xlog.symbols import SymbolTable


def _decode_value(
    encoded: int, ctype: ColumnType, symbols: SymbolTable
) -> ArgValue:
    if ctype is ColumnType.SYMBOL:
        return symbols.resolve(encoded)
    if ctype is ColumnType.I64:
        return encoded
    if ctype is ColumnType.BOOL:
        return "true" if encoded else "false"
    raise ValueError(f"Unknown column type: {ctype!r}")


def decode(
    result: XlogResult, symbol_table: SymbolTable
) -> dict[str, list[GroundAtom]]:
    """Turn every result relation into a list of ``GroundAtom``s."""
    decoded: dict[str, list[GroundAtom]] = {}
    for predicate, relation in result.relations.items():
        column_data = [
            relation.int_columns[name] for name, _ in relation.columns
        ]
        atoms: list[GroundAtom] = []
        for row in range(relation.num_rows):
            args = tuple(
                _decode_value(column_data[col][row], ctype, symbol_table)
                for col, (_name, ctype) in enumerate(relation.columns)
            )
            atoms.append(GroundAtom(predicate=predicate, args=args))
        decoded[predicate] = atoms
    return decoded
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/xlog/test_decode.py -v`
Expected: PASS — 3 passed

- [ ] **Step 5: Commit**

```bash
git add mistaber/xlog/decode.py tests/xlog/test_decode.py
git commit -m "feat(xlog): decode xlog results into mistaber atoms"
```

---

## Task 12: Public `build_artifact` API and integration test

**Files:**
- Modify: `mistaber/xlog/__init__.py` (add `build_artifact`, re-export `get_runner`/`decode`/types)
- Test: `tests/xlog/test_bridge_integration.py`

- [ ] **Step 1: Write the failing test**

`tests/xlog/test_bridge_integration.py`:
```python
"""End-to-end bridge test against a real MistaberEngine."""

from pathlib import Path

import pytest

try:
    import clingo  # noqa: F401

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

from mistaber.xlog import build_artifact

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "mistaber" / "ontology"

pytestmark = pytest.mark.skipif(
    not CLINGO_AVAILABLE, reason="clingo not installed"
)


def test_build_artifact_from_engine_produces_world_relation():
    from mistaber.engine import MistaberEngine

    engine = MistaberEngine(ONTOLOGY_PATH)
    artifact = build_artifact(engine, predicates=["world"])

    assert "world" in artifact.schemas
    assert artifact.schemas["world"].arity == 1
    # Every encoded id resolves back to a string.
    for col in artifact.relations["world"].values():
        for sid in col:
            assert isinstance(artifact.symbol_table.resolve(sid), str)
    assert artifact.provenance["predicates"] == ["world"]


def test_build_artifact_round_trips_to_disk(tmp_path):
    from mistaber.engine import MistaberEngine
    from mistaber.xlog.artifact import load_artifact, save_artifact

    engine = MistaberEngine(ONTOLOGY_PATH)
    artifact = build_artifact(engine, predicates=["world"])
    save_artifact(artifact, tmp_path / "a")
    loaded = load_artifact(tmp_path / "a")
    assert loaded.relations == artifact.relations
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/xlog/test_bridge_integration.py -v`
Expected: FAIL — `ImportError: cannot import name 'build_artifact'`

- [ ] **Step 3: Implement `build_artifact` and finalize the public API**

Replace the contents of `mistaber/xlog/__init__.py` with:
```python
"""xlog bridge — optional GPU logic-programming capability for mistaber.

This subpackage is paradigm-neutral plumbing: it moves mistaber's grounded ASP
atoms into typed xlog relations and decodes results back. It does not contain
halachic semantics. See docs/superpowers/specs/2026-05-17-xlog-mistaber-bridge-design.md
"""

from __future__ import annotations

import datetime as _dt
from pathlib import Path
from typing import Any, Optional, Sequence

from mistaber.xlog.artifact import XlogArtifact, encode_relations
from mistaber.xlog.capability import capability_report, pyxlog_available
from mistaber.xlog.decode import decode
from mistaber.xlog.errors import (
    ArtifactError,
    RunnerError,
    SchemaError,
    XlogBridgeError,
    XlogUnavailable,
)
from mistaber.xlog.extract import GroundAtom, extract_atoms
from mistaber.xlog.runner import (
    ResultRelation,
    XlogProgram,
    XlogResult,
    XlogRunner,
    get_runner,
)
from mistaber.xlog.schema import (
    ColumnType,
    RelationSchema,
    SchemaOverride,
    apply_override,
    infer_schema,
    load_override,
)
from mistaber.xlog.symbols import SymbolTable

OVERRIDE_FILENAME = "xlog_schema.yaml"


def is_available() -> bool:
    """Return True if the xlog runtime is importable."""
    return pyxlog_available()


def build_artifact(
    engine: Any,
    predicates: Optional[Sequence[str]] = None,
    world: Optional[str] = None,
) -> XlogArtifact:
    """Build an xlog artifact from a ``MistaberEngine``'s stable model.

    Args:
        engine: A loaded ``MistaberEngine``.
        predicates: Optional predicate allowlist. Takes precedence over the
            ``export`` list in ``xlog_schema.yaml``.
        world: Optional world to configure on the engine before extraction.
    """
    if world is not None:
        engine.configure(world=world)

    atoms = extract_atoms(engine.atoms())
    inferred = infer_schema(atoms)

    override_path = Path(engine.ontology_path) / OVERRIDE_FILENAME
    override = load_override(override_path)
    if predicates is not None:
        override = SchemaOverride(
            export=tuple(predicates), predicates=override.predicates
        )

    schemas = apply_override(inferred, override)

    symbols = SymbolTable()
    relations = encode_relations(atoms, schemas, symbols)

    provenance: dict[str, Any] = {
        "world": world,
        "predicates": list(predicates) if predicates is not None else None,
        "ontology_path": str(engine.ontology_path),
        "built_at": _dt.datetime.now(_dt.timezone.utc).isoformat(),
    }
    return XlogArtifact(
        schemas=schemas,
        relations=relations,
        symbol_table=symbols,
        provenance=provenance,
    )


__all__ = [
    "is_available",
    "capability_report",
    "build_artifact",
    "get_runner",
    "decode",
    "XlogArtifact",
    "XlogProgram",
    "XlogResult",
    "XlogRunner",
    "ResultRelation",
    "GroundAtom",
    "ColumnType",
    "RelationSchema",
    "SymbolTable",
    "XlogBridgeError",
    "XlogUnavailable",
    "SchemaError",
    "ArtifactError",
    "RunnerError",
]
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/xlog/test_bridge_integration.py -v`
Expected: PASS — 2 passed (or skipped if clingo absent)

- [ ] **Step 5: Run the full bridge suite and lint**

Run: `python -m pytest tests/xlog/ -v`
Expected: PASS — all tests pass (GPU-gated and clingo-gated tests may show as skipped)

Run: `python -m ruff check mistaber/xlog tests/xlog`
Expected: no errors

Run: `python -m mypy mistaber/xlog`
Expected: no errors

- [ ] **Step 6: Commit**

```bash
git add mistaber/xlog/__init__.py tests/xlog/test_bridge_integration.py
git commit -m "feat(xlog): add build_artifact public API and integration test"
```

---

## Self-Review Notes

**Spec coverage:**
- Fact extraction → Task 2. Schema inference + override → Tasks 4–5. Symbol table → Task 3. Artifact (build + Arrow IPC) → Tasks 6–7. Decode → Task 11. Optional-dependency gating → Task 1 (`capability.py`) + `XlogUnavailable` in Task 10. Runner seam (ABC + ≥1 impl) → Tasks 8–10. Plug-in interface (`build_artifact`/`get_runner`/`decode`) → Task 12. Package layout matches the spec's `mistaber/xlog/` table.
- `InProcessRunner` is intentionally scoped to the `logic` backend; `prob`/`solve` backends are deferred to capability sub-projects 1 and 3, consistent with the spec's "out of scope" boundary. This is a deliberate narrowing, noted in Task 10.

**Type consistency:** `GroundAtom`, `ColumnType`, `RelationSchema`, `SchemaOverride`, `XlogArtifact`, `XlogProgram`, `ResultRelation`, `XlogResult`, `SymbolTable` are defined once and used with consistent signatures. `encode_relations`/`infer_schema`/`apply_override`/`decode`/`build_artifact` signatures match across tasks.

**No placeholders:** every code step contains complete, runnable code.
