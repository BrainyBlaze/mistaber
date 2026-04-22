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
    """One recovered (rule_id, head) pair with file provenance."""

    rule_id: str
    predicate: str
    args: list[str]
    source_file: str
    source_line: int  # 1-indexed, line of the asserts clause


# %!trace_rule {"r_id: tail"}  →  rule_id = r_id
_TRACE_RE = re.compile(
    r'^\s*%!trace_rule\s+\{"(?P<rule_id>[a-z][a-z0-9_]*)\s*:'
)

# asserts(WORLD, HEAD) :- BODY.
# HEAD is a flat term: `predicate` or `predicate(arg1,...,argN)`.
# Argument parsing reuses the FLAT_TERM grammar (see milestone 4
# spec §4.2 / tools/lean_audit/atom_normalize.py). We bound the
# predicate identifier directly so the optional arg group reliably
# consumes the whole `(...)` rather than leaving a truncated head.
_ASSERTS_RE = re.compile(
    r'^\s*asserts\(\s*[a-z][a-z0-9_]*\s*,\s*'
    r'(?P<head>[a-z][a-z0-9_]*(?:\([^)]*\))?)'
    r'\s*\)'
)


def parse_trace_rule_comment(line: str) -> str | None:
    """Extract rule_id from a trace_rule comment. Returns None on no match."""
    m = _TRACE_RE.match(line)
    if m is None:
        return None
    return m.group("rule_id")


def _parse_flat_head(head: str) -> tuple[str, list[str]]:
    """Parse `predicate(a,b,c)` or bare `predicate` into (predicate, args).

    Raises ValueError if the head doesn't match FLAT_TERM grammar.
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
    args = [a.strip() for a in args_raw.split(",")]
    return m.group("pred"), args


def extract_rule_heads(paths: Iterable[Path]) -> list[RuleHead]:
    """Scan the given .lp files for trace_rule / asserts pairs."""
    results: list[RuleHead] = []
    for path in paths:
        lines = path.read_text().splitlines()
        pending_rule_id: str | None = None
        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if stripped == "":
                # blank line — pending_rule_id survives
                continue
            rule_id = parse_trace_rule_comment(line)
            if rule_id is not None:
                pending_rule_id = rule_id
                continue
            if pending_rule_id is None:
                continue
            # Any non-blank, non-trace_rule line after a pending id.
            m = _ASSERTS_RE.match(line)
            if m is None:
                # Non-matching clause breaks the pair — drop pending.
                pending_rule_id = None
                continue
            try:
                pred, args = _parse_flat_head(m.group("head"))
            except ValueError:
                pending_rule_id = None
                continue
            results.append(
                RuleHead(
                    rule_id=pending_rule_id,
                    predicate=pred,
                    args=args,
                    source_file=str(path),
                    source_line=idx,
                )
            )
            pending_rule_id = None
    return results
