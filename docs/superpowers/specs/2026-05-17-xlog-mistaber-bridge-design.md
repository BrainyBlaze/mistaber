# xlog↔mistaber Bridge — Design Spec

**Date:** 2026-05-17
**Status:** Approved (brainstorming complete)
**Sub-project:** 0 of 4 (foundation)

## Context

mistaber is a Python halachic reasoning system. It compiles `.hll` ontologies
into ASP `.lp` files and runs them on **clingo** (`MistaberEngine` wraps
`clingo.Control`). Its correctness depends on ASP stable-model semantics:
non-stratified default negation, integrity constraints that prune models, and
preference optimization via `asprin`.

xlog is a GPU-native logic programming language (Rust + CUDA) with four
backends over one frontend: stratified Datalog, probabilistic inference,
SAT/MaxSAT verification, and neural-symbolic training. Python access is via
`pyxlog`. xlog runs only on Linux x86_64 + NVIDIA GPU + CUDA 13.x.

The goal is to leverage three xlog capabilities inside mistaber:

1. **Probabilistic `safek`** — replace discrete safek-resolution policies with
   xlog probabilistic inference.
2. **Neurosymbolic / rule learning** — dILP + neural predicates.
3. **SAT/MaxSAT verification** — check ontology consistency across worlds.

These are three independent integration projects, each with its own
spec → plan → implementation cycle. They share a foundation: a translation
layer that moves mistaber's facts into xlog and results back. **This spec
covers only that foundation — the bridge (sub-project 0).**

xlog cannot be a drop-in clingo replacement (it is stratified Datalog, not full
ASP). The bridge therefore does not replace mistaber's core reasoning; it
exposes xlog as an optional capability layer.

## Scope

### In scope

- Extract grounded atoms from a `MistaberEngine` run.
- Derive a typed xlog schema (auto-inference + YAML override).
- Intern symbolic constants ↔ dense integer IDs (bidirectional symbol table).
- Pack relations into a portable artifact (Arrow IPC).
- Decode xlog result tensors back into mistaber atoms.
- Optional-dependency gating: detect `pyxlog` + CUDA, degrade gracefully.
- Runner seam: an abstract `XlogRunner` plus at least one implementation.

### Out of scope (belongs to sub-projects 1–3)

- Probabilistic `p::` annotations, dILP example sets, SAT CNF emission.
- Any xlog program text carrying halachic semantics.
- The capability logic itself.

The bridge is paradigm-neutral plumbing: it moves typed relations in and out.
Each downstream sub-project supplies its own xlog program text and result
interpretation.

## Architecture

### Package layout

New subpackage `mistaber/xlog/`, mirroring existing `engine/`, `dsl/`, `viz/`,
`corpus/`:

```
mistaber/xlog/
  __init__.py     # capability detection, public API (is_available, build_artifact, get_runner, decode)
  extract.py      # MistaberEngine model -> structured GroundAtom
  schema.py       # schema auto-inference + override loading
  symbols.py      # bidirectional symbol table (intern / resolve)
  artifact.py     # artifact build / serialize / load (Arrow IPC)
  runner.py       # XlogRunner ABC + InProcessRunner, SubprocessRunner
  decode.py       # xlog result tensors -> mistaber atoms
  errors.py       # XlogUnavailable, SchemaError, ...
```

Optional schema override file: `mistaber/ontology/xlog_schema.yaml`.

### Data flow

```
MistaberEngine.atoms()
  -> extract              -> [GroundAtom(predicate, args)]
  -> schema.infer+override -> [RelationSchema]
  -> symbols.intern       -> SymbolTable + integer columns
  -> artifact.build       -> XlogArtifact (schema + columns + symtab + provenance)
  -> runner.run(artifact, program_text) -> result columns
  -> decode               -> [GroundAtom] back in mistaber terms
```

### Key data structures

- `GroundAtom(predicate: str, args: tuple[str | int, ...])` — one extracted fact.
- `ColumnType` enum: `SYMBOL`, `I64`, `BOOL` — the full set ASP grounding can
  produce.
- `RelationSchema(predicate, arity, columns: list[(name, ColumnType)])`.
- `SymbolTable` — `intern(str) -> int`, `resolve(int) -> str`; per-artifact,
  serialized with it.
- `XlogArtifact` — schema set + per-relation integer columns (Arrow) + symbol
  table + provenance metadata.

## Schema: auto-inference + override

Auto-inference groups extracted atoms by `(predicate, arity)`. Per column:

- all values integer → `I64`;
- all values `true`/`false` → `BOOL`;
- otherwise → `SYMBOL`.

Default column names are `c0, c1, ...`.

The override file `xlog_schema.yaml` handles what auto-inference cannot:

1. **Meaningful column names** — `safek(kind, world, action, food, context)`.
2. **Forced type** — e.g. a numeric ID that must stay `symbol`.
3. **Predicate allowlist** — which predicates to export at all. mistaber's
   stable model is large; without selection the artifact fills with noise.

```yaml
# mistaber/ontology/xlog_schema.yaml
export:            # allowlist; empty => all predicates
  - safek
  - forbidden
  - volume
predicates:
  safek:
    columns: [kind, world, action, food, context]
    types:   [symbol, symbol, symbol, symbol, symbol]
  volume:
    columns: [food, ml]
    types:   [symbol, i64]
```

Auto-inference works with no file present; the override only refines. A
mismatch between override and observed atoms raises `SchemaError` naming the
predicate.

## Artifact format

`XlogArtifact` is portable and readable without xlog/GPU. A directory (or zip):

```
artifact/
  manifest.json       # schema, provenance, symbol-table metadata
  symbols.arrow       # symbol table: (id:i64, text:utf8)
  rel_safek.arrow     # one Arrow IPC file per relation, integer columns
  rel_forbidden.arrow
  ...
```

`manifest.json` carries provenance: mistaber version, ontology hash, world set,
engine config, timestamp. This gives reproducibility and lets a runner reject
an incompatible artifact.

Arrow IPC is chosen because it is language-neutral, zero-copy, and xlog already
supports Arrow C Data — the xlog-side runner reads columns directly.

## Runner seam + optional-dependency gating

```python
class XlogRunner(ABC):
    @abstractmethod
    def run(self, artifact: XlogArtifact, program: XlogProgram) -> XlogResult: ...
```

`XlogProgram` (supplied by sub-projects 1–3) = xlog source text + which
relations are inputs + which are query outputs. `XlogResult` = result columns +
metadata.

Implementations:

- **`InProcessRunner`** — calls `pyxlog` directly. Works where `pyxlog` + CUDA
  are present.
- **`SubprocessRunner`** — runs a worker command (from config) that loads the
  artifact from disk, calls `pyxlog`, writes a result artifact. Machine-neutral:
  the worker command is a config parameter, with no hard-coded WSL/Docker/OS
  assumption.
- `RemoteRunner` — future; same interface.

Runner selection is by config / env variable, default `auto` (in-process if
available, otherwise a clear error).

### Gating

xlog is **not** a hard dependency — only an optional extra `mistaber[xlog]`.
`mistaber/xlog/__init__.py` exposes:

- `is_available() -> bool`
- `capability_report() -> dict` — is `pyxlog` importable? is a CUDA device
  present? is a runner configured?

Every public bridge entry point raises a single typed `XlogUnavailable` with an
actionable message when xlog is unavailable. Sub-projects 1–3 catch it and fall
back to pure-clingo behavior.

## Plug-in interface for sub-projects 1–3

```python
from mistaber.xlog import build_artifact, get_runner, decode, is_available

artifact = build_artifact(engine, predicates=[...], world=...)   # bridge
program  = MyCapability.emit_program(artifact.schema)            # sub-project
result   = get_runner().run(artifact, program)                  # bridge
atoms    = decode(result, artifact.symbol_table)                 # bridge
```

A sub-project writes only `emit_program(schema) -> XlogProgram` and the
interpretation of `result`. Everything else is shared.

## Testing strategy

- Bridge core (`extract`, `schema`, `symbols`, `artifact`, `decode`) is pure
  Python with no GPU — unit-testable everywhere.
- Fixture: a small ontology subset → known atom set → assert schema, symbol
  table, and artifact round-trip (build → serialize → load → equality).
- `InProcessRunner` tests are skip-marked when xlog is unavailable.
- `SubprocessRunner` is tested with a mock worker that echoes a known result.

## Open questions deferred to later sub-projects

- Probabilistic `safek`: how mistaber's safek atoms map to `p::` annotations,
  and where probabilities come from (source reliability? expert priors?).
- Neurosymbolic: what counts as training data, and what the induced rules feed
  back into.
- SAT verification: how cross-world contradictions are encoded as constraints.
