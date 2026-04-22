"""Typed normalization of scenario-level grounded atoms.

Milestone 4 (spec: `docs/superpowers/specs/2026-04-21-milestone-4-
typed-reflected-semantics-bridge.md`). Normalizes the four
scenario-level predicate classes `holds/2`, `holds_via/3`, `derives/2`,
and `safek/5` into deterministic structured records, with a narrow
grammar pinned to the milestone-3 snapshot's observed atom shapes.

Design non-negotiables (spec §1.3 / §3.1):

1. Accept only the explicit grammar in §4.2. No best-effort parsing.
2. Any atom that fails the grammar is appended to a scenario-level
   unsupported bucket with `{predicate_class, raw, reason}` — never
   silently dropped.
3. `derives` is stricter: the extractor must pair each accepted
   `derives` atom with a `witness_rule` drawn from the reflected
   rule/scope snapshot. Atoms with no such witness route to
   unsupported. This is the F3 contract in the spec — accepted
   `derives` rows always carry `witness_rule`.
4. Per-scenario normalization counts satisfy the invariant
   `typed + unsupported = raw` for every predicate class, so the
   strict gate in `generate_report.py` can cheaply verify the
   normalizer didn't lose atoms.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

# Grammar regexes — pinned to the milestone-3 snapshot's observed atom
# shapes. No whitespace inside atoms (clingo emits tight form).
#
# IDENT = [a-z][a-z0-9_]*; ARG = IDENT (no integers observed in the
# scenario classes per §4.2 validation note); FLAT_TERM is one-level
# deep (head(ARG, ..., ARG) or bare ident).
_IDENT = r"[a-z][a-z0-9_]*"
_ARG = _IDENT
_FLAT_TERM = rf"(?P<head>{_IDENT})(?:\((?P<args>{_ARG}(?:,{_ARG})*)\))?"

_HOLDS_RE = re.compile(rf"^holds\({_FLAT_TERM},(?P<world>{_IDENT})\)$")

# `holds_via` uses a named-group capture pattern. Origins are exactly
# `asserted | endorsed | inherited(WORLD)` per §4.2 evidence.
_HOLDS_VIA_RE = re.compile(
    rf"^holds_via\("
    rf"(?P<origin>asserted|endorsed|inherited\((?P<inh_world>{_IDENT})\)),"
    rf"(?P<head>{_IDENT})(?:\((?P<args>{_ARG}(?:,{_ARG})*)\))?,"
    rf"(?P<world>{_IDENT})\)$"
)

_DERIVES_RE = re.compile(
    rf"^derives\((?P<world>{_IDENT}),"
    rf"(?P<head>{_IDENT})(?:\((?P<args>{_ARG}(?:,{_ARG})*)\))?\)$"
)

_SAFEK_RE = re.compile(
    rf"^safek\("
    rf"(?P<kind>{_IDENT}),"
    rf"(?P<world>{_IDENT}),"
    rf"(?P<action>{_IDENT}),"
    rf"(?P<subject>{_IDENT}),"
    rf"(?P<context>{_IDENT})\)$"
)

PREDICATE_CLASSES = ("holds", "holds_via", "derives", "safek")


@dataclass(frozen=True)
class UnsupportedAtom:
    """One scenario-level atom that failed normalization."""

    scenario_id: str
    world: str
    predicate_class: str
    raw: str
    reason: str


def _split_args(args_capture: str | None) -> list[str]:
    """Return the arg list from an optional regex capture. Empty if None
    (for bare-head terms like `no_sakana`)."""
    if args_capture is None or args_capture == "":
        return []
    return args_capture.split(",")


def _normalize_holds(raw: str) -> dict | None:
    m = _HOLDS_RE.match(raw)
    if m is None:
        return None
    return {
        "predicate": m.group("head"),
        "args": _split_args(m.group("args")),
        "world": m.group("world"),
    }


def _normalize_holds_via(raw: str) -> dict | None:
    m = _HOLDS_VIA_RE.match(raw)
    if m is None:
        return None
    origin_label = m.group("origin")
    if origin_label == "asserted":
        origin: dict[str, str] = {"kind": "asserted"}
    elif origin_label == "endorsed":
        origin = {"kind": "endorsed"}
    else:
        origin = {"kind": "inherited", "world": m.group("inh_world")}
    return {
        "origin": origin,
        "predicate": m.group("head"),
        "args": _split_args(m.group("args")),
        "world": m.group("world"),
    }


def _head_matches(rule_head: dict, head_pred: str, head_args: list[str]) -> bool:
    """Check whether a reflected rule's structured head (`{predicate,
    args}`) pattern-matches the derives atom's (predicate, args) under
    uppercase-variable unification.

    Matching semantics (milestone 5 Phase 5 reconciliation 2026-04-22):
      * `rule_head.predicate` must equal `head_pred` verbatim.
      * `len(rule_head.args)` must equal `len(head_args)`.
      * Each rule-head arg is a tagged dict
        ``{"value": str, "is_variable": bool}`` emitted by the
        extractor at `tools/lean_audit/rule_head_extract.py:_tag_arg`
        based on the raw token's first character (uppercase ASCII =
        variable). For each argument position, either
          (a) the rule-head arg carries `is_variable == True` (it is
              an ASP variable and matches any concrete value), OR
          (b) `is_variable == False` and `value` must equal the atom
              arg verbatim.

    The tag is set at ONE place in the pipeline (extraction), so both
    this relation and the Lean-side `argMatch` / `argsMatch` /
    `headUnifies` relations read the same boolean rather than each
    re-deriving uppercase-detection independently. This is the
    semantic anchor the zero-axiom Lean bridge theorem
    `bridge.derives.witness_rule_head_matches_snapshot` is written
    against — see `lean/Mistaber/Bridge/Rules.lean`.

    Legacy compatibility: if a rule-head arg is a bare string rather
    than a tagged dict (e.g. fixtures constructed prior to this
    reconciliation), the uppercase-first-character heuristic is
    applied on the fly. Production code paths always emit tagged
    dicts via the extractor.
    """
    if rule_head.get("predicate", "") != head_pred:
        return False
    rargs = rule_head.get("args", []) or []
    if len(rargs) != len(head_args):
        return False
    for ra, da in zip(rargs, head_args):
        if isinstance(ra, dict):
            if ra.get("is_variable") is True:
                continue
            if ra.get("value", "") != da:
                return False
            continue
        # Legacy bare-string fallback — uppercase-first-char check.
        if isinstance(ra, str) and ra and ra[0].isupper():
            continue
        if ra != da:
            return False
    return True


def _normalize_derives(
    raw: str,
    *,
    rules_index: dict[str, dict],
    scopes_index: dict[tuple[str, str], bool],
) -> tuple[dict | None, str | None]:
    """Parse + join against the reflected rule/scope snapshot.

    Returns `(row, None)` on success or `(None, reason)` on failure.
    A parse success followed by a failed witness-rule join is a
    failure — the F3 contract requires `witness_rule` on every
    accepted row.

    Milestone 5 Phase 5 (P5-A rebaseline): head-match is now REQUIRED.
    The milestone-4 lex-smallest-scope heuristic picked rules whose
    heads didn't correspond to the derives atom's predicate/args and
    silently fabricated provenance (e.g. choosing
    `r_bb_beheima_achiila` whose head is `issur(achiila, M,
    d_oraita)` as the witness for a `derives(mechaber,
    forbidden(...))` atom). The new contract requires the reflected
    rule's structured head to pattern-match the derives atom's
    (predicate, args) under uppercase-variable unification. Atoms
    whose world carries no head-matching rule route to
    `normalization_unsupported` with reason
    `"no-rule-with-head-match-in-world"` — there is NO lex-smallest
    fallback.
    """
    m = _DERIVES_RE.match(raw)
    if m is None:
        return None, "grammar"
    world = m.group("world")
    head = m.group("head")
    args = _split_args(m.group("args"))
    # Witness-rule join: scope(rule, world) must hold AND the rule's
    # structured head must match the atom's (predicate, args) under
    # uppercase-variable unification.
    candidates = [
        rid
        for rid, rinfo in rules_index.items()
        if (rid, world) in scopes_index
        and _head_matches(rinfo.get("head") or {}, head, args)
    ]
    if not candidates:
        return None, "no-rule-with-head-match-in-world"
    # Deterministic pick: lexicographically smallest rule id.
    candidates.sort()
    witness_rule = candidates[0]
    return (
        {
            "world": world,
            "predicate": head,
            "args": args,
            "witness_rule": witness_rule,
        },
        None,
    )


def _normalize_safek(raw: str) -> dict | None:
    m = _SAFEK_RE.match(raw)
    if m is None:
        return None
    return {
        "kind": m.group("kind"),
        "world": m.group("world"),
        "action": m.group("action"),
        "subject": m.group("subject"),
        "context": m.group("context"),
    }


def normalize_scenario(
    *,
    scenario_id: str,
    scenario_world: str,
    raw_holds: Iterable[str],
    raw_holds_via: Iterable[str],
    raw_derives: Iterable[str],
    raw_safek: Iterable[str],
    rules: Iterable[dict],
    scopes: Iterable[dict],
) -> dict:
    """Normalize one scenario's atom lists into the typed + counts shape.

    Returns a dict with keys
      `holds_typed`, `holds_via_typed`, `derives_typed`, `safek_typed`,
      `normalization_counts`, `normalization_unsupported`.

    The `unsupported` list records per-atom failure with enough
    provenance (scenario, world, class, raw, reason) that `--strict`
    can cite the offending atom directly.

    `rules` and `scopes` are the snapshot's reflected rule / scope
    lists (as emitted by `_extract_priorities` — each rule entry has
    an `id`; each scope has `rule` + `world`). They are only
    consulted for the `derives` witness-rule join.
    """

    rules_index = {r["id"]: r for r in rules}
    scopes_index = {(s["rule"], s["world"]): True for s in scopes}

    holds_typed: list[dict] = []
    holds_via_typed: list[dict] = []
    derives_typed: list[dict] = []
    safek_typed: list[dict] = []
    unsupported: list[UnsupportedAtom] = []

    raw_holds_list = list(raw_holds)
    raw_holds_via_list = list(raw_holds_via)
    raw_derives_list = list(raw_derives)
    raw_safek_list = list(raw_safek)

    for raw in raw_holds_list:
        row = _normalize_holds(raw)
        if row is None:
            unsupported.append(
                UnsupportedAtom(
                    scenario_id=scenario_id,
                    world=scenario_world,
                    predicate_class="holds",
                    raw=raw,
                    reason="grammar",
                )
            )
        else:
            holds_typed.append(row)

    for raw in raw_holds_via_list:
        row = _normalize_holds_via(raw)
        if row is None:
            unsupported.append(
                UnsupportedAtom(
                    scenario_id=scenario_id,
                    world=scenario_world,
                    predicate_class="holds_via",
                    raw=raw,
                    reason="grammar",
                )
            )
        else:
            holds_via_typed.append(row)

    for raw in raw_derives_list:
        row, reason = _normalize_derives(raw, rules_index=rules_index, scopes_index=scopes_index)
        if row is None:
            unsupported.append(
                UnsupportedAtom(
                    scenario_id=scenario_id,
                    world=scenario_world,
                    predicate_class="derives",
                    raw=raw,
                    reason=reason or "grammar",
                )
            )
        else:
            derives_typed.append(row)

    for raw in raw_safek_list:
        row = _normalize_safek(raw)
        if row is None:
            unsupported.append(
                UnsupportedAtom(
                    scenario_id=scenario_id,
                    world=scenario_world,
                    predicate_class="safek",
                    raw=raw,
                    reason="grammar",
                )
            )
        else:
            safek_typed.append(row)

    def _class_counts(pc: str, raw_count: int, typed_count: int) -> dict[str, int]:
        unsup = sum(1 for u in unsupported if u.predicate_class == pc)
        return {"raw": raw_count, "typed": typed_count, "unsupported": unsup}

    counts = {
        "holds": _class_counts("holds", len(raw_holds_list), len(holds_typed)),
        "holds_via": _class_counts("holds_via", len(raw_holds_via_list), len(holds_via_typed)),
        "derives": _class_counts("derives", len(raw_derives_list), len(derives_typed)),
        "safek": _class_counts("safek", len(raw_safek_list), len(safek_typed)),
    }

    return {
        "holds_typed": holds_typed,
        "holds_via_typed": holds_via_typed,
        "derives_typed": derives_typed,
        "safek_typed": safek_typed,
        "normalization_counts": counts,
        "normalization_unsupported": [
            {
                "scenario_id": u.scenario_id,
                "world": u.world,
                "predicate_class": u.predicate_class,
                "raw": u.raw,
                "reason": u.reason,
            }
            for u in unsupported
        ],
    }
