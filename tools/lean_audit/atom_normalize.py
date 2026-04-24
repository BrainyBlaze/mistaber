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

# M12 Phase 12B.1: runtime provenance companion atom.
# `holds_via_rule(Origin, Prop, World, ImmediateRule, SourceRule)` where
# ImmediateRule and SourceRule are bare identifiers (rule-id terms).
# Emitted by `mistaber/dsl/worlds/kripke_rules.hll` producer rules.
_HOLDS_VIA_RULE_RE = re.compile(
    rf"^holds_via_rule\("
    rf"(?P<origin>asserted|endorsed|inherited\((?P<inh_world>{_IDENT})\)),"
    rf"(?P<head>{_IDENT})(?:\((?P<args>{_ARG}(?:,{_ARG})*)\))?,"
    rf"(?P<world>{_IDENT}),"
    rf"(?P<immediate_rule>{_IDENT}),"
    rf"(?P<source_rule>{_IDENT})\)$"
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

# Milestone 6 Phase B body-witness antecedents. Each captures the
# shape emitted by `mistaber analyze` for the three body-evaluation
# facts that engine/safek.lp:23 reads:
#
#   policy(World, safek_issur, strict).
#   madrega_of_safek(World, Action, Subject, Context, Level).
#   unresolved_safek(World, Action, Subject, Context).  -- optional
#
# `policy/3` is deliberately narrow: we only care about
# `policy(_, safek_issur, _)` for the safek-doraita chumra witness.
# Other policy flavours (minhag_region, shiur_system, etc.) are not
# witnesses, so they are grammar-rejected into the policy unsupported
# bucket.
_POLICY_RE = re.compile(
    rf"^policy\("
    rf"(?P<world>{_IDENT}),"
    rf"safek_issur,"
    rf"(?P<mode>{_IDENT})\)$"
)

_MADREGA_OF_SAFEK_RE = re.compile(
    rf"^madrega_of_safek\("
    rf"(?P<world>{_IDENT}),"
    rf"(?P<action>{_IDENT}),"
    rf"(?P<subject>{_IDENT}),"
    rf"(?P<context>{_IDENT}),"
    rf"(?P<madrega>{_IDENT})\)$"
)

_UNRESOLVED_SAFEK_RE = re.compile(
    rf"^unresolved_safek\("
    rf"(?P<world>{_IDENT}),"
    rf"(?P<action>{_IDENT}),"
    rf"(?P<subject>{_IDENT}),"
    rf"(?P<context>{_IDENT})\)$"
)

# M7 Phase 7A: universal-producer body-witness antecedents. The
# `priorities.lp:18` family emits `derives(W, Conclusion)` from a body
# that mentions `active_in_world(R, W), rule_concludes(R, Conclusion),
# rule_conditions_met(R)`. The Python normalizer uses
# `active_in_world(R, W)` + `rule_conditions_met(R)` as the reflected
# evidence channel for the `.activeRuleConditions` body witness (the
# `rule_concludes/2` fact is head-match-equivalent to the extractor's
# existing `_head_matches` check and isn't re-checked here). See
# `/tmp/m7_phase_7a_decision.md` for the route decision.
_ACTIVE_IN_WORLD_RE = re.compile(rf"^active_in_world\((?P<rule>{_IDENT}),(?P<world>{_IDENT})\)$")

_RULE_CONDITIONS_MET_RE = re.compile(rf"^rule_conditions_met\((?P<rule>{_IDENT})\)$")

# Milestone 6 Phase B: the sole derives-producing rule in today's
# pinned catalog (engine/safek.lp:23). When this rule is the witness,
# we require all three antecedent classes to agree with the derives
# atom's (world, action, subject, context) tuple. Other witness rules
# are handled by the M7 Phase 7A universal-producer arm (requires
# `active_in_world(rule, world)` + `rule_conditions_met(rule)` as
# body evidence); there is NO `.absent` fallback.
_SAFEK_DORAITA_RULE_ID = "r_safek_doraita_chumra_derives"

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


def _origin_key(origin: dict) -> tuple[str, str]:
    """Hashable origin key for matching holds_via_typed ↔ holds_via_rule atoms.

    Mirrors `_normalize_holds_via`'s origin dict shape:
      - ``{"kind": "asserted"}`` → ``("asserted", "")``
      - ``{"kind": "endorsed"}`` → ``("endorsed", "")``
      - ``{"kind": "inherited", "world": W}`` → ``("inherited", W)``
    """
    kind = origin.get("kind", "")
    if kind == "inherited":
        return ("inherited", str(origin.get("world", "")))
    return (kind, "")


def _parse_holds_via_rule(raw: str) -> dict | None:
    """Parse a `holds_via_rule/5` companion atom into its keyed shape.

    M12 Phase 12B.1: emitted by `mistaber/dsl/worlds/kripke_rules.hll`
    producer rules alongside every `holds_via/3` atom. Provides runtime
    provenance attribution for the Lean audit spine (spec §3.3).

    Returns ``None`` on grammar failure (caller decides whether to track
    as unsupported; the current implementation tolerates silent skip
    because `holds_via_rule` is an attribution augmentation — if we fail
    to parse one, the paired `holds_via_typed` row simply gets empty
    rule strings, which the Lean side handles without crashing).
    """
    m = _HOLDS_VIA_RULE_RE.match(raw)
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
        "immediate_rule": m.group("immediate_rule"),
        "source_rule": m.group("source_rule"),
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


def _build_safek_doraita_body_witness(
    *,
    world: str,
    args: list[str],
    safek_index: set[tuple[str, str, str, str, str]],
    policy_index: set[tuple[str, str]],  # (world, mode)
    madrega_index: dict[tuple[str, str, str, str], str],
) -> dict | None:
    """Milestone 6 Phase B Task 6: assemble the typed body-witness for
    a `r_safek_doraita_chumra_derives` derives atom by joining against
    the three antecedents from `engine/safek.lp:23`:

      safek(forbidden, W, Action, Subject, Context).
      policy(W, safek_issur, strict).
      madrega_of_safek(W, Action, Subject, Context, Level).

    Returns the body-witness dict on full match, or `None` when any
    antecedent is missing / disagrees with the derives atom's
    (world, action, subject, context) tuple. The derives atom's args
    are taken in the canonical forbidden-head order:
    `[Action, Subject, Context]`.

    The match is strict: each antecedent must carry the exact same
    (world, action, subject, context) tuple as the atom. A
    same-context antecedent in a different world does NOT witness
    this atom's body.
    """
    if len(args) != 3:
        return None
    action, subject, context = args
    # policy(W, safek_issur, strict) — the mode is authoritative.
    if (world, "strict") not in policy_index:
        return None
    # safek(forbidden, W, Act, F, Ctx)
    if ("forbidden", world, action, subject, context) not in safek_index:
        return None
    # madrega_of_safek(W, Act, F, Ctx, Level)
    madrega_key = (world, action, subject, context)
    if madrega_key not in madrega_index:
        return None
    return {
        "kind": "safek_doraita_chumra",
        "world": world,
        "action": action,
        "subject": subject,
        "context": context,
        "madrega": madrega_index[madrega_key],
    }


def _normalize_derives(
    raw: str,
    *,
    rules_index: dict[str, dict],
    scopes_index: dict[tuple[str, str], bool],
    safek_index: set[tuple[str, str, str, str, str]],
    policy_index: set[tuple[str, str]],
    madrega_index: dict[tuple[str, str, str, str], str],
    active_in_world_index: set[tuple[str, str]],
    rule_conditions_met_index: set[str],
) -> tuple[dict | None, str | None]:
    """Parse + join against the reflected rule/scope snapshot and
    attach a typed body witness.

    Returns `(row, None)` on success or `(None, reason)` on failure.
    A parse success followed by a failed witness-rule join is a
    failure — the F3 contract requires `witness_rule` on every
    accepted row.

    Milestone 5 Phase 5 (P5-A rebaseline): head-match is REQUIRED.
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

    Milestone 7 Phase 7A (2026-04-23): every accepted derives row now
    carries a content-bearing typed body witness. The M6 `.absent`
    placeholder is RETIRED.
      * When the witness rule is `r_safek_doraita_chumra_derives`
        (reflected from `engine/safek.lp:23`), the three antecedents
        `safek/5`, `policy/3`, `madrega_of_safek/5` MUST be present
        and agree on (world, action, subject, context). On success
        the witness is `{kind: "safek_doraita_chumra", ...}`.
      * For any other producer rule (the universal `priorities.lp:18`
        family), the scenario MUST carry both
        `active_in_world(rule, world)` AND `rule_conditions_met(rule)`.
        On success the witness is
        `{kind: "active_rule_conditions", rule, world,
          conditions_met_flag: True}`.
      * Rows that satisfy head-match but lack the body evidence for
        their producer route to `normalization_unsupported` with
        reason `"missing-safek-doraita-body-witness"` (safek arm)
        or `"no-active-rule-witness"` (universal arm).

    This is the load-bearing contract behind
    `paper.sec5.soundness.derives_has_active_rule` — the Lean side's
    `Snapshot.derivesHonestAll` predicate enforces exactly the shape
    this function emits.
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
        if (rid, world) in scopes_index and _head_matches(rinfo.get("head") or {}, head, args)
    ]
    if not candidates:
        return None, "no-rule-with-head-match-in-world"
    # Deterministic pick: lexicographically smallest rule id.
    candidates.sort()
    witness_rule = candidates[0]

    # M7 Phase 7A: attach a content-bearing typed body witness. Two
    # arms — safek-doraita (M6) and universal active-rule (new) —
    # enumerated explicitly, with no `.absent` fallback.
    if witness_rule == _SAFEK_DORAITA_RULE_ID:
        body = _build_safek_doraita_body_witness(
            world=world,
            args=args,
            safek_index=safek_index,
            policy_index=policy_index,
            madrega_index=madrega_index,
        )
        if body is None:
            return None, "missing-safek-doraita-body-witness"
    else:
        # Universal-producer arm: require both `active_in_world(rule,
        # world)` and `rule_conditions_met(rule)` to be present in the
        # scenario. On today's catalog `rule_conditions_met` is
        # emitted by no rule, so this arm is dormant — but structurally
        # reachable under any future catalog that emits either of
        # the consumer-only predicates.
        if (witness_rule, world) not in active_in_world_index:
            return None, "no-active-rule-witness"
        if witness_rule not in rule_conditions_met_index:
            return None, "no-active-rule-witness"
        body = {
            "kind": "active_rule_conditions",
            "rule": witness_rule,
            "world": world,
            "conditions_met_flag": True,
        }

    return (
        {
            "world": world,
            "predicate": head,
            "args": args,
            "witness_rule": witness_rule,
            "body_witness": body,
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
    raw_policy: Iterable[str] = (),
    raw_madrega_of_safek: Iterable[str] = (),
    raw_unresolved_safek: Iterable[str] = (),
    raw_active_in_world: Iterable[str] = (),
    raw_rule_conditions_met: Iterable[str] = (),
    raw_holds_via_rule: Iterable[str] = (),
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

    Milestone 6 Phase B (Task 6): new optional raw-atom inputs feed
    the derives body-witness surface. The existing four
    predicate classes in `normalization_counts` are UNCHANGED — the
    body-witness antecedents (`policy/3`, `madrega_of_safek/5`,
    `unresolved_safek/4`) are not tracked in count-balance because
    they are scenario-level context, not first-class atom classes in
    the reflected schema (§4.2). Adding them to count-balance would
    force a snapshot-schema churn that buys nothing for the bridge.
    """

    rules_index = {r["id"]: r for r in rules}
    scopes_index = {(s["rule"], s["world"]): True for s in scopes}

    # Body-witness indexes. Built once per scenario, consulted by
    # `_normalize_derives` for each derives atom. Grammar-rejected
    # antecedents (unlikely but possible if the CLI output drifts)
    # simply don't contribute; they do not short-circuit the scenario.
    policy_index: set[tuple[str, str]] = set()
    for raw in raw_policy:
        m = _POLICY_RE.match(raw)
        if m is not None:
            policy_index.add((m.group("world"), m.group("mode")))

    safek_index: set[tuple[str, str, str, str, str]] = set()
    for raw in raw_safek:
        m = _SAFEK_RE.match(raw)
        if m is not None:
            safek_index.add(
                (
                    m.group("kind"),
                    m.group("world"),
                    m.group("action"),
                    m.group("subject"),
                    m.group("context"),
                )
            )

    madrega_index: dict[tuple[str, str, str, str], str] = {}
    for raw in raw_madrega_of_safek:
        m = _MADREGA_OF_SAFEK_RE.match(raw)
        if m is not None:
            madrega_index[
                (
                    m.group("world"),
                    m.group("action"),
                    m.group("subject"),
                    m.group("context"),
                )
            ] = m.group("madrega")

    # `raw_unresolved_safek` is typed-emitted below after the
    # `unsupported` list is initialized (grammar failures need to
    # route into that bucket). Keep the raw list here and defer the
    # typed emission.
    raw_unresolved_safek_list = list(raw_unresolved_safek)

    # M7 Phase 7A: indexes for the universal-producer body-witness
    # arm (`.activeRuleConditions`). Grammar-rejected atoms are
    # silently dropped — the universal arm's absence is the signal,
    # and the derives-row routing already emits
    # `no-active-rule-witness` when the required evidence is missing.
    active_in_world_index: set[tuple[str, str]] = set()
    for raw in raw_active_in_world:
        m = _ACTIVE_IN_WORLD_RE.match(raw)
        if m is not None:
            active_in_world_index.add((m.group("rule"), m.group("world")))

    rule_conditions_met_index: set[str] = set()
    for raw in raw_rule_conditions_met:
        m = _RULE_CONDITIONS_MET_RE.match(raw)
        if m is not None:
            rule_conditions_met_index.add(m.group("rule"))

    holds_typed: list[dict] = []
    holds_via_typed: list[dict] = []
    derives_typed: list[dict] = []
    safek_typed: list[dict] = []
    unsupported: list[UnsupportedAtom] = []

    # M7 Phase 7B: typed emission of `unresolved_safek/4` atoms for the
    # universal safek bridge theorem
    # (`safek_no_permission_under_unresolved` at
    # `lean/Mistaber/Bridge/Safek.lean`). The Lean side decodes the
    # typed list into `List RUnresolvedSafek` on each `RScenario` so
    # the decidable `Snapshot.noPermittedUnderUnresolvedAll` hypothesis
    # can range over it without pulling String-parsing (and therefore
    # propext) through Lean core. Grammar-rejected raws route to the
    # scenario's unsupported bucket with predicate_class
    # `unresolved_safek` so drift is surfaced instead of silently
    # dropped. Per-class counts remain the four normalized classes
    # (`holds`/`holds_via`/`derives`/`safek`); unresolved-safek rows
    # are body-witness context, not a fifth counted class.
    unresolved_safek_typed: list[dict] = []
    for raw in raw_unresolved_safek_list:
        m = _UNRESOLVED_SAFEK_RE.match(raw)
        if m is None:
            unsupported.append(
                UnsupportedAtom(
                    scenario_id=scenario_id,
                    world=scenario_world,
                    predicate_class="unresolved_safek",
                    raw=raw,
                    reason="grammar",
                )
            )
            continue
        unresolved_safek_typed.append(
            {
                "world": m.group("world"),
                "action": m.group("action"),
                "subject": m.group("subject"),
                "context": m.group("context"),
            }
        )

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

    # M12 Phase 12B.1: build a (origin_key, predicate, args_tuple, world)
    # index of holds_via_rule/5 companion atoms so each holds_via_typed
    # row can be decorated with its immediate_rule + source_rule.
    hv_rule_index: dict[tuple[tuple[str, str], str, tuple[str, ...], str], tuple[str, str]] = {}
    for raw in raw_holds_via_rule:
        parsed = _parse_holds_via_rule(raw)
        if parsed is None:
            continue
        key = (
            _origin_key(parsed["origin"]),
            parsed["predicate"],
            tuple(parsed["args"]),
            parsed["world"],
        )
        hv_rule_index[key] = (parsed["immediate_rule"], parsed["source_rule"])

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
            # Attach runtime provenance attribution if a companion atom
            # is present. Empty strings are reserved for the (hopefully
            # unreachable) case where the kripke_rules producer failed
            # to emit a pairing — Lean consumers treat empty as absent.
            key = (
                _origin_key(row["origin"]),
                row["predicate"],
                tuple(row["args"]),
                row["world"],
            )
            immediate, source = hv_rule_index.get(key, ("", ""))
            row["immediate_rule"] = immediate
            row["source_rule"] = source
            holds_via_typed.append(row)

    for raw in raw_derives_list:
        row, reason = _normalize_derives(
            raw,
            rules_index=rules_index,
            scopes_index=scopes_index,
            safek_index=safek_index,
            policy_index=policy_index,
            madrega_index=madrega_index,
            active_in_world_index=active_in_world_index,
            rule_conditions_met_index=rule_conditions_met_index,
        )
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
        # M7 Phase 7B: typed unresolved-safek list ({world, action,
        # subject, context}) consumed by the Lean `RScenario` bridge
        # theorem `safek_no_permission_under_unresolved`. Parsed once
        # here in Python so the Lean side never pulls `String.split`
        # (which would transit propext). The raw `unresolved_safek`
        # list is still preserved on the scenario (extractor copies
        # `sc.update(typed)` on top, so original raws survive).
        "unresolved_safek_typed": unresolved_safek_typed,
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
