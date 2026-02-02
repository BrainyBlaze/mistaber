# Policy Derivation + Global Policy Guardrails (Design)

Date: 2026-02-02
Status: Approved
Scope: Define production-grade semantics for `policy/3` across all worlds in a single solve, with deterministic guardrails; unify `bitul_threshold/1` to a single source of truth.

## 1. Problem / Motivation

The engine and ontology already *consume* `policy/3` (e.g. safek resolution and shiur selection), but `policy/3` is not reliably defined as an effective, world-complete predicate. This creates:

- Missing policy facts in some solves (especially for multi-world `compare()` which solves once).
- Ambiguous or multi-valued results when world-agnostic consumers exist (notably `policy(_, shiur_system, System)` in `shiur.lp`).
- Test/scenario bypasses where `policy/3` can be asserted directly, masking policy-layer regressions.
- Duplicate sources for `bitul_threshold/1` (ontology hardcoded value + engine-derived values), producing multiple thresholds in one solve.

## 2. Goals / Requirements

Hard requirements:

- `policy/3` is the ontology-facing, effective policy predicate.
- `policy/3` exists coherently for all `world(W)` in a single solve, so `compare()` can reason across worlds without per-world re-solving.
- Per-world overrides take precedence over defaults.
- Defaults are filled only for policy types that have `config_policy(P,V)` present (no hidden ASP-side fallbacks unless explicitly added later).
- Determinism: one value per `(W,P)`; fail fast on conflicts.
- Extensibility: add new policy types and global knobs without refactoring consumers.
- Production guardrails: prevent bypassing the policy system by asserting `policy/3` directly.

## 3. Key Design Decisions (Confirmed)

### 3.1 `policy/3` derivation model

We introduce a strict, stratified input layer:

- `config_policy(P,V)` is runtime-global input (injected from Python).
- `policy_override(W,P,V)` is the only per-world input layer (e.g., ontology/world files or scenario facts).
- `policy/3` is derived, effective, and consumed by the ontology/engine rules.

Derivation precedence:

1. If `policy_override(W,P,V)` exists, then `policy(W,P,V)` is derived from it.
2. Otherwise, if `config_policy(P,V)` exists, derive `policy(W,P,V)` for every `world(W)`.

### 3.2 Global-in-solve policy types

Some policy consumers are world-agnostic today (specifically, `policy(_, shiur_system, System)` in `mistaber/ontology/base/shiur.lp`).

To preserve deterministic semantics without a broad refactor to world-scope all shiur logic, we define:

- `policy_global_type(shiur_system).`

Rules:

- Global policy types must exist for every `world(W)` in the solve.
- Global policy types must be uniform across worlds (same `V` for all `W`).
- Per-world overrides for global types are forbidden; they may only be configured via `config_policy/2`.

### 3.3 Determinism and bypass prevention

Guardrails:

- Functional uniqueness of effective policy:
  - Reject any model containing both `policy(W,P,V1)` and `policy(W,P,V2)` for `V1 != V2`.
- Validate `policy_override/3` and `config_policy/2` against schema sorts (`policy_type/1`, `policy_value/2`) and world existence.
- Disallow injecting `policy/3` directly:
  - Require every `policy(W,P,V)` to be explainable by derivation from inputs (`policy_derived/3`).

## 4. `bitul_threshold/1` Single Source of Truth (Confirmed)

`bitul_threshold/1` must be single-valued within a solve. Today, `mistaber/ontology/base/shiur.lp` asserts `bitul_threshold(60).` unconditionally while `mistaber/engine/policy.lp` can derive `bitul_threshold(57)` based on runtime policy. This can yield multiple thresholds at once.

Resolution:

- Remove unconditional `bitul_threshold(60).` from `mistaber/ontology/base/shiur.lp`.
- Derive `bitul_threshold/1` only from policy in `mistaber/engine/policy.lp`:
  - `bitul_threshold(57)` iff `policy(_, shiur_system, chazon_ish)`
  - `bitul_threshold(60)` iff `policy(_, shiur_system, rav_chaim_naeh)`
- Add a uniqueness constraint:
  - Reject any model with two different thresholds.

## 5. Testing Implications (Confirmed)

- ASP-level safek tests must not assert `policy/3` directly; they must inject policy via:
  - `config_policy(safek_issur, strict|lenient).` (runtime-global default)
  - optionally `policy_override(W, safek_issur, ...).` (per-world override)
- Safek tests must also provide `config_policy(shiur_system, ...)` because `shiur_system` is global-in-solve and must exist for all worlds under the new guardrails.
- Add focused policy-layer ASP tests to validate:
  - default-fill across all worlds
  - override precedence
  - forbidden overrides for global types
  - `policy/3` bypass prevention
  - `bitul_threshold/1` uniqueness + correctness
