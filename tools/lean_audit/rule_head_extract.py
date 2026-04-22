"""Rule-head extraction from generated .lp modules (milestone 5 §3.4).

The generated `mistaber/ontology/worlds/*.lp` and
`mistaber/ontology/corpus/**/*.lp` modules carry:

    %!trace_rule {"r_id: asserts derived"}
    asserts(WORLD, HEAD) :- BODY.

The trace_rule comment pairs a rule id with the asserts clause that
IMMEDIATELY follows (allowing blank lines; disallowing intervening
comments or non-matching clauses). `HEAD` is a flat term —
`predicate(arg1,...,argN)` or bare `predicate` — that this module
parses into a structured RuleHead.

This pairing primitive is the F3 source of truth. We do NOT try to
infer heads from the raw body of `asserts(...) :- ...` at match
time; we require the preceding trace_rule comment so rule_id and
head are explicitly co-located by the code generator.

Note on the asserts regex: the plan's original version used
`[^)]+(?:\\([^)]*\\))?` for the head group. Python regex `[^)]+` is
greedy and doesn't backtrack to a shorter match once the rest of
the pattern succeeds, so a functional head like
`issur(achiila, M, d_oraita)` was captured truncated as
`issur(achiila, M, d_oraita` (missing the trailing paren). The
version below bounds the predicate identifier explicitly then
optionally consumes a balanced `(...)` argument group, which
captures the full head as expected. See the milestone 5 phase-3
executor report for the plan-mismatch surface.
"""

from __future__ import annotations

import dataclasses
import re
from pathlib import Path
from typing import Iterable


@dataclasses.dataclass(frozen=True)
class RuleHead:
    """One recovered (rule_id, head) pair with file provenance.

    Milestone 5 Phase 5 reconciliation (2026-04-22): `args` is a list
    of tagged-arg dicts `{"value": str, "is_variable": bool}` rather
    than raw strings. The `is_variable` tag is set at extraction time
    based on the first character of the raw token — uppercase ASCII
    means the arg is an ASP variable and pattern-matches any concrete
    value under the Python normalizer's head-match semantics at
    `tools/lean_audit/atom_normalize.py:_head_matches`. Moving the
    decision to this boundary lets the Lean side model the tag
    structurally (`RTaggedArg.isVariable : Bool`) without having to
    reach into `String.data` / `Char.isUpper`, which pull
    `[propext, Classical.choice, Quot.sound]` and would defeat the
    zero-axiom bridge contract.
    """

    rule_id: str
    predicate: str
    args: list[dict]  # each arg is {"value": str, "is_variable": bool}
    source_file: str
    source_line: int  # 1-indexed, line of the asserts clause


# %!trace_rule {"r_id: tail"}  →  rule_id = r_id
_TRACE_RE = re.compile(
    r'^\s*%!trace_rule\s+\{"(?P<rule_id>[a-z][a-z0-9_]*)\s*:'
)

# rule(r_id).  — flat provenance-metadata fact used by engine/safek.lp
# (milestone 5 Phase 5 P5-A rebaseline). When a `.lp` file carries
# raw ASP `rule(r_id).` provenance for a producer rule that the HLL
# compiler did NOT emit a `%!trace_rule` comment for, we fall back on
# the "next-clause" pairing: the very next non-blank, non-comment,
# non-provenance-fact line is expected to be the rule's
# `asserts/derives` head. See `extract_rule_heads` for the control
# flow. The pairing is strict: a non-matching clause breaks the pair.
_RULE_FACT_RE = re.compile(r'^\s*rule\(\s*(?P<rule_id>[a-z][a-z0-9_]*)\s*\)\s*\.')

# Other provenance facts that may appear between a `rule(r_id).`
# declaration and the actual producer rule (scope/makor/madrega all
# reference the same r_id and do not break the pending-rule pair).
_PROVENANCE_FACT_RE = re.compile(
    r'^\s*(?:scope|makor|madrega)\(\s*[a-z][a-z0-9_]*\s*,'
)

# asserts(WORLD, HEAD) :- BODY.  OR  derives(WORLD, HEAD) :- BODY.
# HEAD is a flat term: `predicate` or `predicate(arg1,...,argN)`.
# Argument parsing reuses the FLAT_TERM grammar (see milestone 4
# spec §4.2 / tools/lean_audit/atom_normalize.py). We bound the
# predicate identifier directly so the optional arg group reliably
# consumes the whole `(...)` rather than leaving a truncated head.
# Milestone 5 Phase 5: generalized to match `derives(...)` as well
# as `asserts(...)` so the `derives/2` producer at engine/safek.lp:23
# can pair with the `rule(r_safek_doraita_chumra_derives).` fact
# and yield a non-empty structured head on the reflected rule layer.
_ASSERTS_RE = re.compile(
    # World arg: lowercase constant (mechaber, rema, ...) OR uppercase
    # variable (W). Milestone 5 Phase 5: the sole `derives/2` producer
    # at engine/safek.lp:23 is variable-quantified — `derives(W, ...)`
    # — so the world-constant regex (lowercase only) would not match.
    r'^\s*(?:asserts|derives)\(\s*[A-Za-z][A-Za-z0-9_]*\s*,\s*'
    r'(?P<head>[a-z][a-z0-9_]*(?:\([^)]*\))?)'
    r'\s*\)'
)


def parse_trace_rule_comment(line: str) -> str | None:
    """Extract rule_id from a trace_rule comment. Returns None on no match."""
    m = _TRACE_RE.match(line)
    if m is None:
        return None
    return m.group("rule_id")


def _is_variable_token(token: str) -> bool:
    """Return True iff the token is an ASP variable by uppercase-first-char.

    Milestone 5 Phase 5 reconciliation: this is the SEMANTIC BOUNDARY
    where the uppercase-variable decision is made. Downstream consumers
    (both Python's `_head_matches` and the Lean-side `argMatch` /
    `argsMatch` / `headUnifies` relations) consume the tag verbatim
    and never re-derive it. Anchored on the same rule as the pre-
    reconciliation `_head_matches` at `atom_normalize.py:146`
    (`ra[0].isupper()`).
    """
    if not token:
        return False
    first = token[0]
    return "A" <= first <= "Z"


def _tag_arg(token: str) -> dict:
    """Wrap a raw token into the tagged-arg shape."""
    return {"value": token, "is_variable": _is_variable_token(token)}


def _parse_flat_head(head: str) -> tuple[str, list[dict]]:
    """Parse `predicate(a,b,c)` or bare `predicate` into (predicate, tagged_args).

    Each arg in the returned list is a dict
    ``{"value": str, "is_variable": bool}`` — see `_is_variable_token`
    for the tagging rule. Raises ValueError if the head doesn't match
    FLAT_TERM grammar.
    """
    head = head.strip()
    if "(" not in head:
        if not re.fullmatch(r"[a-z][a-z0-9_]*", head):
            raise ValueError(f"invalid bare head: {head!r}")
        return head, []
    m = re.fullmatch(
        r"(?P<pred>[a-z][a-z0-9_]*)\((?P<args>[^)]*)\)", head
    )
    if m is None:
        raise ValueError(f"invalid head grammar: {head!r}")
    args_raw = m.group("args").strip()
    if args_raw == "":
        return m.group("pred"), []
    args = [_tag_arg(a.strip()) for a in args_raw.split(",")]
    return m.group("pred"), args


def extract_rule_heads(paths: Iterable[Path]) -> list[RuleHead]:
    """Scan the given .lp files for rule-head pairs.

    Two pairing modes are supported:

    1. `%!trace_rule` comment pairing (original): a trace_rule comment
       paired with the IMMEDIATELY-following `asserts/derives` clause.
       This mode is used by the HLL compiler's `@rule` directive, which
       auto-emits the trace_rule comment.

    2. `rule(r_id).` fact pairing (milestone 5 Phase 5 P5-A rebaseline):
       a raw ASP `rule(r_id).` fact paired with the NEXT `asserts/derives`
       clause in the same file. Intermediate `scope/makor/madrega` facts
       about the SAME rule are ignored (they do not break the pair); a
       non-matching, non-provenance clause DOES break the pair. This
       mode covers the sole `derives/2` producer at engine/safek.lp:23
       (annotated with `rule(r_safek_doraita_chumra_derives).`) where
       the HLL compiler did not emit a trace_rule comment.

    Mode (1) takes precedence: if both a trace_rule comment and a
    rule(r_id). fact are pending, the `asserts/derives` clause pairs
    with the most recent pending id (the trace_rule one, since it
    necessarily came later if both fire). In practice the two modes
    are used in disjoint files.
    """
    results: list[RuleHead] = []
    for path in paths:
        lines = path.read_text().splitlines()
        # Two pending slots track the two independent pairing modes.
        # `pending_trace` (Mode 1) requires an IMMEDIATE follow — only
        # a blank line may intervene before the asserts/derives clause;
        # any comment or other clause cancels the pair (preserving the
        # strict pre-milestone-5 contract and its regression tests).
        # `pending_rule` (Mode 2) tolerates intervening provenance
        # facts (scope/makor/madrega on the same r_id) and even
        # intervening unrelated ASP rules (e.g. the `unknown/...safek/...`
        # clauses between `rule(r_safek_doraita_chumra_derives).` and
        # the target `derives(...)` clause in engine/safek.lp). It pairs
        # with the FIRST `asserts/derives` clause encountered; all
        # prior non-matching lines are silent passthroughs.
        # Mode 1 takes precedence: if both slots are pending at the
        # asserts/derives clause, Mode 1 wins (it is by construction
        # the more proximate intent).
        pending_trace: str | None = None
        pending_rule: str | None = None
        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if stripped == "":
                continue  # blank — both pendings survive
            # Mode 1: %!trace_rule comment. Overwrites Mode 1 pending;
            # Mode 2 pending is preserved but shadowed.
            rule_id = parse_trace_rule_comment(line)
            if rule_id is not None:
                pending_trace = rule_id
                continue
            # Comments break Mode 1's strict pairing (original contract)
            # but not Mode 2's relaxed pairing.
            if stripped.startswith("%"):
                pending_trace = None
                continue
            # Mode 2: rule(r_id). fact overwrites the Mode 2 pending.
            m_rule_fact = _RULE_FACT_RE.match(line)
            if m_rule_fact is not None:
                pending_rule = m_rule_fact.group("rule_id")
                # A rule-fact line also cancels any in-flight Mode 1
                # pending (we wouldn't expect a trace_rule followed
                # by a rule-fact in practice, but if it happens we
                # treat the rule-fact as the new, canceling marker).
                pending_trace = None
                continue
            # Sibling provenance facts (scope/makor/madrega) are
            # passthrough for BOTH modes — they neither pair nor break.
            if _PROVENANCE_FACT_RE.match(line):
                continue
            # Any other clause: look for the asserts/derives head.
            m = _ASSERTS_RE.match(line)
            if m is None:
                # Non-match. Under Mode 1 this breaks the pair.
                # Under Mode 2, it's a silent passthrough.
                pending_trace = None
                continue
            try:
                pred, args = _parse_flat_head(m.group("head"))
            except ValueError:
                pending_trace = None
                continue
            # Mode 1 precedence.
            rid_to_pair = pending_trace or pending_rule
            if rid_to_pair is None:
                continue
            results.append(
                RuleHead(
                    rule_id=rid_to_pair,
                    predicate=pred,
                    args=args,
                    source_file=str(path),
                    source_line=idx,
                )
            )
            # Consuming the asserts clause clears BOTH pendings so the
            # next rule starts fresh.
            pending_trace = None
            pending_rule = None
    return results
