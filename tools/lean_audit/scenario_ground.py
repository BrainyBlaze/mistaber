"""Scenario-grounded reflection.

For every entry in the pinned catalog (`scenario_catalog.CATALOG`),
invoke ``mistaber analyze`` under the scenario's pinned world and
capture the grounded ``holds/2``, ``holds_via/3``, ``derives/2``, and
``safek/5`` atoms.

Design contract (review 2026-04-21, revised):

* **Pinned catalog only.** No discovery; the scenario list and the
  world each one runs under are authoritative.
* **Robust extraction.** A failed ``mistaber analyze`` run does NOT
  abort the whole snapshot. Each scenario row records its own
  ``status`` (``"ok" | "failed"``), ``error_kind``, and
  ``error_message``. Atom lists on a failed scenario are empty but the
  row still appears in the snapshot.
* **Separate from `unsupported`.** `unsupported` means "reflection
  shape mismatch we saw but could not route structurally"; a failed
  scenario is an *execution failure*, not a shape mismatch. Mixing
  them would destroy the audit's honest semantics.
* **Strict gate downstream.** `generate_report.py --strict` refuses to
  emit a report when any catalog scenario has
  ``status == "failed"``. The report still materialises; the strict
  exit code just signals "don't trust the proofs on a partial
  catalog." That gives observability (JSON row is there) without
  honesty loss (proofs can't land).
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from tools.lean_audit.scenario_catalog import CATALOG, ScenarioSpec

REPO_ROOT = Path(__file__).resolve().parents[2]
ONTOLOGY_DIR = REPO_ROOT / "mistaber" / "ontology"

# Stable, per-repo/worktree temp namespace. Parallel audits from
# different worktrees or branches must not clobber each other's
# scenario temp files (review 2026-04-21 follow-up). We hash the
# absolute REPO_ROOT so every distinct worktree gets its own temp
# directory. The scrubber below strips the hash from serialised
# errors, so determinism of the snapshot row is preserved.
_REPO_HASH = hashlib.sha256(str(REPO_ROOT.resolve()).encode("utf-8")).hexdigest()[:12]
_TMP_NAMESPACE = f"mistaber-audit-{_REPO_HASH}"
_TMP_BASE = Path(os.environ.get("TMPDIR", "/tmp")) / _TMP_NAMESPACE

# Regex to recognise atom prefixes we care about in the analyze output.
# The CLI returns a list of strings like "holds(issur(achiila,m1,d_oraita),mechaber)";
# we split by the outermost predicate name.
_ATOM_PREFIX_HOLDS = "holds("
_ATOM_PREFIX_HOLDS_VIA = "holds_via("
# M12 Phase 12B.1: runtime provenance companion for holds_via/3.
# Pairs with a holds_via_typed atom to attach immediate_rule + source_rule
# (first-hop / source-chain attribution). Parsed separately because the
# `holds_via(` prefix-match ordering must check this prefix FIRST (longer
# prefix wins) so `holds_via_rule(` does not fall into the `holds_via`
# bucket.
_ATOM_PREFIX_HOLDS_VIA_RULE = "holds_via_rule("
_ATOM_PREFIX_DERIVES = "derives("
_ATOM_PREFIX_SAFEK = "safek("
# Milestone 6 Phase B (Task 6): derives body-witness antecedents.
# These ARE present in the raw `mistaber analyze` output already; the
# original `_filter_atoms` just wasn't bucketing them. They are NOT
# new predicate classes for count-balance purposes — they feed the
# derives body-witness attachment in `atom_normalize.normalize_scenario`.
_ATOM_PREFIX_POLICY = "policy("
_ATOM_PREFIX_MADREGA_OF_SAFEK = "madrega_of_safek("
_ATOM_PREFIX_UNRESOLVED_SAFEK = "unresolved_safek("
# M7 Phase 7A: universal-producer body-witness antecedents.
# `active_in_world/2` is live on the pinned catalog (mistaber analyze
# emits ~266 entries per scenario); `rule_conditions_met/1` is
# dormant (consumer-only in today's ontology). Both are captured
# unconditionally so a future catalog that exercises the universal
# `priorities.lp:18` producer path has its evidence channel ready.
_ATOM_PREFIX_ACTIVE_IN_WORLD = "active_in_world("
_ATOM_PREFIX_RULE_CONDITIONS_MET = "rule_conditions_met("

_HLL_DIRECTIVE_RE = re.compile(r"^\s*@")
_ASP_COMMENT_RE = re.compile(r"^\s*%")


@dataclasses.dataclass
class ScenarioResult:
    id: str
    world: str
    path: str
    status: str  # "ok" or "failed"
    duration_ms: int
    holds: list[str]
    holds_via: list[str]
    # M12 Phase 12B.1: runtime provenance companion — one atom per
    # holds_via row attaching (immediate_rule, source_rule).
    holds_via_rule: list[str]
    derives: list[str]
    safek: list[str]
    # Milestone 6 Phase B (Task 6): body-witness antecedent buckets.
    # Ordering of these three fields is stable for JSON determinism;
    # adding more antecedents in future milestones appends, never
    # re-orders.
    policy: list[str] = dataclasses.field(default_factory=list)
    madrega_of_safek: list[str] = dataclasses.field(default_factory=list)
    unresolved_safek: list[str] = dataclasses.field(default_factory=list)
    # M7 Phase 7A: universal-producer body-witness antecedent buckets.
    # Appended after the M6 triple for JSON-determinism stability.
    active_in_world: list[str] = dataclasses.field(default_factory=list)
    rule_conditions_met: list[str] = dataclasses.field(default_factory=list)
    error_kind: str = ""
    error_message: str = ""


def _which_mistaber() -> str | None:
    return shutil.which("mistaber")


def _scrub_paths(text: str, tmp_path: Path) -> str:
    """Strip host-filesystem paths out of CLI error output.

    Motivation (review 2026-04-21 M2 + follow-up):
      - `mistaber analyze` cites the scenario temp path in stderr.
      - The temp path now includes a 12-char `_REPO_HASH` so parallel
        worktrees don't collide — but that hash is worktree-specific
        and would make the serialised error non-deterministic across
        machines / clones.
    Both concerns are solved by scrubbing any reference to the
    per-repo temp namespace out of the error text.

    Scrubbing patterns (in order):
      1. The exact tmp_path string → `<scenario-tmp>`
      2. Any `/tmp/mistaber-audit-<hex>/...` absolute path
         (including current and any other worktree's hash) →
         `<scenario-tmp>`
      3. Any `TMPDIR`-rooted variant (`$TMPDIR/mistaber-audit-.../...`)
         → `<scenario-tmp>`
    """
    scrubbed = text.replace(str(tmp_path), "<scenario-tmp>")
    # Match our per-repo namespace with any hash suffix, from either
    # `/tmp/` or a custom `TMPDIR`. `[^\s:]+` trails until a space or
    # colon so we don't over-scrub messages that happen to mention
    # the namespace in passing.
    scrubbed = re.sub(
        r"(?:/tmp|" + re.escape(str(Path(os.environ.get("TMPDIR", "/tmp")))) + r")"
        r"/mistaber-audit-[0-9a-f]+/[^\s:]+",
        "<scenario-tmp>",
        scrubbed,
    )
    return scrubbed


def _strip_to_asp(hll_text: str) -> str:
    """Remove HLL-only constructs so `mistaber analyze` can consume the file.

    * Lines starting with ``@`` are HLL directives (``@world``,
      ``@rule``, ``@show``, ``@makor``, ``@madrega``, etc.). The
      analyze command doesn't accept them — they belong in the HLL
      compiler, not in runtime scenario injection. Strip them.
    * Lines starting with ``%`` are ASP / HLL comments. Keep-or-strip
      doesn't matter for correctness, but stripping keeps the temp
      file smaller and the subprocess output cleaner.
    * Everything else is pure ASP (facts and rules) and passes
      through unchanged.
    """
    out_lines: list[str] = []
    for line in hll_text.splitlines():
        if _HLL_DIRECTIVE_RE.match(line):
            continue
        if _ASP_COMMENT_RE.match(line):
            continue
        out_lines.append(line)
    return "\n".join(out_lines) + "\n"


def _filter_atoms(atoms: list[str]) -> dict[str, list[str]]:
    """Split the analyze atom list by the predicate prefixes we care
    about. Each bucket is sorted for determinism.

    Milestone 6 Phase B (Task 6): added `policy`, `madrega_of_safek`,
    and `unresolved_safek` buckets for derives body-witness evidence.
    Prefix-matching ordering is load-bearing: `madrega_of_safek(`
    must be checked BEFORE the naked `safek(` prefix so those atoms
    don't fall into the safek bucket.

    M7 Phase 7A: added `active_in_world` and `rule_conditions_met`
    buckets for the universal-producer body-witness arm. On today's
    catalog `rule_conditions_met/1` is consumer-only (empty), but the
    bucket is reserved so any future catalog that emits the predicate
    feeds the `.activeRuleConditions` witness path without re-plumbing.
    """
    buckets: dict[str, list[str]] = {
        "holds": [],
        "holds_via": [],
        "holds_via_rule": [],
        "derives": [],
        "safek": [],
        "policy": [],
        "madrega_of_safek": [],
        "unresolved_safek": [],
        "active_in_world": [],
        "rule_conditions_met": [],
    }
    for a in atoms:
        # Longer prefix check first so `holds_via_rule(` never falls
        # into the `holds_via` bucket.
        if a.startswith(_ATOM_PREFIX_HOLDS_VIA_RULE):
            buckets["holds_via_rule"].append(a)
        elif a.startswith(_ATOM_PREFIX_HOLDS_VIA):
            buckets["holds_via"].append(a)
        elif a.startswith(_ATOM_PREFIX_HOLDS):
            buckets["holds"].append(a)
        elif a.startswith(_ATOM_PREFIX_DERIVES):
            buckets["derives"].append(a)
        elif a.startswith(_ATOM_PREFIX_MADREGA_OF_SAFEK):
            # Must come before the naked `safek(` check.
            buckets["madrega_of_safek"].append(a)
        elif a.startswith(_ATOM_PREFIX_UNRESOLVED_SAFEK):
            buckets["unresolved_safek"].append(a)
        elif a.startswith(_ATOM_PREFIX_SAFEK):
            buckets["safek"].append(a)
        elif a.startswith(_ATOM_PREFIX_POLICY):
            buckets["policy"].append(a)
        elif a.startswith(_ATOM_PREFIX_ACTIVE_IN_WORLD):
            buckets["active_in_world"].append(a)
        elif a.startswith(_ATOM_PREFIX_RULE_CONDITIONS_MET):
            buckets["rule_conditions_met"].append(a)
    for k in buckets:
        buckets[k].sort()
    return buckets


def ground_one(spec: ScenarioSpec, exe: str | None = None) -> ScenarioResult:
    """Ground one catalog entry under its pinned world.

    Never raises. Returns a `ScenarioResult` with status="failed" on
    any error path so the snapshot can carry the failure information.
    """
    exe = exe or _which_mistaber()
    path = REPO_ROOT / spec.path
    start = time.perf_counter()

    def _fail(kind: str, msg: str) -> ScenarioResult:
        dur = int((time.perf_counter() - start) * 1000)
        return ScenarioResult(
            id=spec.id,
            world=spec.world,
            path=spec.path,
            status="failed",
            duration_ms=dur,
            holds=[],
            holds_via=[],
            holds_via_rule=[],
            derives=[],
            safek=[],
            policy=[],
            madrega_of_safek=[],
            unresolved_safek=[],
            active_in_world=[],
            rule_conditions_met=[],
            error_kind=kind,
            error_message=msg[:500],
        )

    if exe is None:
        return _fail("cli-missing", "mistaber CLI not on PATH")
    if not path.exists():
        return _fail("file-missing", f"scenario path not found: {spec.path}")

    try:
        hll_text = path.read_text(encoding="utf-8")
    except Exception as e:  # pragma: no cover
        return _fail("read-error", str(e))

    stripped = _strip_to_asp(hll_text)
    # Use a STABLE-but-worktree-namespaced temp path. A plain shared
    # path (`/tmp/mistaber-audit/scenario_<id>.lp`) would race across
    # parallel worktrees/branches (review 2026-04-21 follow-up).
    # Namespacing by `sha256(REPO_ROOT)[:12]` keeps each worktree's
    # temps isolated — and `_scrub_paths` strips the hash from
    # serialised errors so determinism of the snapshot row is
    # preserved across machines / clones.
    _TMP_BASE.mkdir(parents=True, exist_ok=True)
    tmp_path = _TMP_BASE / f"scenario_{spec.id}.lp"
    tmp_path.write_text(stripped, encoding="utf-8")

    cmd = [
        exe,
        "--ontology",
        str(ONTOLOGY_DIR),
        "--format",
        "json",
        "analyze",
        str(tmp_path),
        "--world",
        spec.world,
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired:
        tmp_path.unlink(missing_ok=True)
        return _fail("timeout", "analyze timed out after 90s")
    tmp_path.unlink(missing_ok=True)

    if proc.returncode != 0:
        # Scrub the stable temp path from stderr before serialising.
        # The path itself is deterministic now, but we still want to
        # avoid leaking host-filesystem layout into the snapshot — any
        # `/tmp/mistaber-audit/...` reference gets collapsed to a
        # generic placeholder.
        stderr = (proc.stderr or "").strip()
        stderr = _scrub_paths(stderr, tmp_path)
        return _fail("analyze-exit", f"exit {proc.returncode}: {stderr[:400]}")

    try:
        parsed = json.loads(proc.stdout)
    except json.JSONDecodeError as e:
        return _fail("json-parse", f"{e}: stdout starts with {proc.stdout[:120]!r}")

    atoms = parsed.get("atoms", [])
    if not isinstance(atoms, list):
        return _fail("atoms-shape", f"expected list, got {type(atoms).__name__}")

    buckets = _filter_atoms([str(a) for a in atoms])
    dur = int((time.perf_counter() - start) * 1000)
    return ScenarioResult(
        id=spec.id,
        world=spec.world,
        path=spec.path,
        status="ok",
        duration_ms=dur,
        holds=buckets["holds"],
        holds_via=buckets["holds_via"],
        holds_via_rule=buckets["holds_via_rule"],
        derives=buckets["derives"],
        safek=buckets["safek"],
        policy=buckets["policy"],
        madrega_of_safek=buckets["madrega_of_safek"],
        unresolved_safek=buckets["unresolved_safek"],
        active_in_world=buckets["active_in_world"],
        rule_conditions_met=buckets["rule_conditions_met"],
    )


def ground_catalog() -> list[ScenarioResult]:
    """Ground every pinned scenario. Returns rows sorted by `id`."""
    exe = _which_mistaber()
    results: list[ScenarioResult] = []
    for spec in CATALOG:
        results.append(ground_one(spec, exe=exe))
    results.sort(key=lambda r: r.id)
    return results


def to_dict(r: ScenarioResult) -> dict:
    """Serialise a result row.

    `duration_ms` is intentionally zeroed in the serialised form —
    wall-clock timing varies run-to-run and would break the
    snapshot-hash determinism contract. The actual timing is still
    available on the dataclass (`r.duration_ms`) for human log output
    in the CLI driver, just not in the deterministic JSON artifact.

    Milestone 6 Phase B (Task 6): `policy`, `madrega_of_safek`, and
    `unresolved_safek` body-witness antecedent buckets are emitted
    alongside the four scenario-level predicate classes. They are
    always present (possibly empty) on every row for schema stability.

    M7 Phase 7A: `active_in_world` and `rule_conditions_met` are
    appended for the universal-producer body-witness arm. Schema
    stability is preserved — older consumers that only know the
    four scenario-level classes still see a superset of the M6 shape.
    """
    return {
        "id": r.id,
        "world": r.world,
        "path": r.path,
        "status": r.status,
        "duration_ms": 0,
        "holds": list(r.holds),
        "holds_via": list(r.holds_via),
        "holds_via_rule": list(r.holds_via_rule),
        "derives": list(r.derives),
        "safek": list(r.safek),
        "policy": list(r.policy),
        "madrega_of_safek": list(r.madrega_of_safek),
        "unresolved_safek": list(r.unresolved_safek),
        "active_in_world": list(r.active_in_world),
        "rule_conditions_met": list(r.rule_conditions_met),
        "error_kind": r.error_kind,
        "error_message": r.error_message,
    }


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=None)
    ns = ap.parse_args()
    rows = ground_catalog()
    payload = {"scenarios": [to_dict(r) for r in rows]}
    blob = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if ns.out:
        ns.out.parent.mkdir(parents=True, exist_ok=True)
        ns.out.write_text(blob, encoding="utf-8")
        print(f"wrote {ns.out.relative_to(REPO_ROOT)}")
    else:
        print(blob)
    ok = sum(1 for r in rows if r.status == "ok")
    failed = sum(1 for r in rows if r.status == "failed")
    print(f"  ok={ok} failed={failed} total={len(rows)}")
    for r in rows:
        if r.status == "failed":
            print(f"  ! {r.id}: {r.error_kind} — {r.error_message}")
