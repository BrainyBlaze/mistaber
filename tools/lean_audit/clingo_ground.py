"""Clingo-grounded reflection helper.

Invokes the ``mistaber`` CLI (which routes through ``MistaberEngine`` and
forbids raw ``clingo`` use per ``CLAUDE.md``) to produce ground-atom
dumps for a fixed set of predicates. The JSON extractor then consumes
the dumps as supplementary reflected facts so the rule-shaped ontology
semantics (in ``kripke_rules.lp``, ``priorities.lp``, ``safek.lp``) no
longer vanish into the ``unsupported`` bucket.

Scope:

* We query only **base-grounded** predicates in this milestone —
  predicates whose ground instances do not depend on a seeded
  scenario. Concretely: ``accessible/2`` (cross-check against direct
  extraction), ``active_in_world/2``, ``scope/2``, ``override/3``,
  ``overridden/2``. Predicates like ``holds_via/3``, ``derives/2``,
  ``safek/5`` return empty at base because they depend on injected
  ``asserts/2`` and rule-body facts — a scenario-grounded layer is a
  later milestone.
* We never parse raw ASP. The boundary is ``mistaber query <pattern>``
  with named-variable patterns so the CLI returns JSON with variable
  bindings (e.g. ``{"R": "...", "W": "..."}``), not opaque atom
  strings.
* Output is a ``GroundingResult`` — canonical, sorted, deterministic
  so snapshot hashing stays stable.

This module never mutates the repo. It only spawns a short-lived
``mistaber`` subprocess and parses its JSON output.
"""

from __future__ import annotations

import dataclasses
import json
import shutil
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ONTOLOGY_DIR = REPO_ROOT / "mistaber" / "ontology"

# Base-grounded predicates we pull. The left side is the pattern with
# named variables (stable column order across runs); the right side is
# a human-readable key used as the JSON section name in the snapshot.
BASE_PATTERNS: list[tuple[str, str]] = [
    ("accessible(C, P)", "accessible"),
    ("active_in_world(R, W)", "active_in_world"),
    ("scope(R, W)", "scope"),
    ("override(L, WIN, W)", "override"),
    ("overridden(P, W)", "overridden"),
]


@dataclasses.dataclass(frozen=True)
class GroundingResult:
    """Structured output of a grounding run.

    * ``atoms`` — maps the human-readable key (second column of
      ``BASE_PATTERNS``) to a list of atom dicts returned by the CLI,
      sorted deterministically.
    * ``cli_version`` — ``mistaber --help`` header hash, for provenance.
    * ``errors`` — non-fatal error messages (e.g. a pattern the CLI
      rejected); never silently suppressed.
    """

    atoms: dict[str, list[dict[str, str]]]
    cli_version: str
    errors: list[str]


def _which_mistaber() -> str:
    exe = shutil.which("mistaber")
    if exe is None:
        raise RuntimeError("mistaber CLI not on PATH — install via `pip install -e .` at repo root")
    return exe


def _cli_version(exe: str) -> str:
    """Pull a short identifying line from ``mistaber --help``. The CLI
    itself does not expose ``--version``; using the first usage line is
    sufficient to detect version drift that might change atom shapes."""
    try:
        r = subprocess.run([exe, "--help"], capture_output=True, text=True, timeout=10)
        first = (r.stdout or r.stderr).splitlines()[0] if r.stdout or r.stderr else ""
        return first.strip()
    except Exception:
        return "unknown"


def _ground_one(
    exe: str, ontology: Path, pattern: str, timeout: int = 60
) -> tuple[list[dict[str, str]], str | None]:
    """Run one ``mistaber query <pattern>`` invocation and return the
    parsed JSON rows plus an optional error."""
    cmd = [exe, "--ontology", str(ontology), "--format", "json", "query", pattern]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return [], f"timeout: mistaber query {pattern!r} after {timeout}s"
    if r.returncode != 0:
        return [], (
            f"mistaber exit {r.returncode} on pattern {pattern!r}: {(r.stderr or '').strip()[:500]}"
        )
    if not r.stdout.strip():
        return [], None
    try:
        parsed = json.loads(r.stdout)
    except json.JSONDecodeError as e:
        return [], f"JSON parse: {e} on pattern {pattern!r}"
    if not isinstance(parsed, list):
        return [], f"expected JSON list, got {type(parsed).__name__} on {pattern!r}"
    # Canonicalise each row: all values stringified, rows sorted by
    # their tuple representation so the output is deterministic.
    rows: list[dict[str, str]] = []
    for item in parsed:
        if not isinstance(item, dict):
            continue  # _atom-style fallback rows are ignored; named vars produce dicts
        rows.append({k: str(v) for k, v in item.items()})
    rows.sort(key=lambda r: tuple(sorted(r.items())))
    return rows, None


def ground_all(
    ontology: Path = ONTOLOGY_DIR, patterns: list[tuple[str, str]] | None = None
) -> GroundingResult:
    """Run every pattern in ``BASE_PATTERNS`` and return one
    ``GroundingResult``. A failure on any individual pattern produces
    an entry in ``errors`` but does not abort the run — partial
    grounding is more useful than silent failure."""
    exe = _which_mistaber()
    patterns = patterns or BASE_PATTERNS
    atoms: dict[str, list[dict[str, str]]] = {}
    errors: list[str] = []
    for pat, key in patterns:
        rows, err = _ground_one(exe, ontology, pat)
        atoms[key] = rows
        if err is not None:
            errors.append(err)
    return GroundingResult(
        atoms={k: atoms[k] for k in sorted(atoms)},
        cli_version=_cli_version(exe),
        errors=errors,
    )


def to_dict(result: GroundingResult) -> dict:
    """Serialise a ``GroundingResult`` to a JSON-ready dict with
    deterministic key ordering."""
    return {
        "cli_version": result.cli_version,
        "atoms": {k: result.atoms[k] for k in sorted(result.atoms)},
        "errors": list(result.errors),
    }


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out", type=Path, default=None, help="If set, write canonical JSON to this path."
    )
    ns = ap.parse_args()
    res = ground_all()
    blob = json.dumps(to_dict(res), indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if ns.out:
        ns.out.parent.mkdir(parents=True, exist_ok=True)
        ns.out.write_text(blob, encoding="utf-8")
        print(f"wrote {ns.out.relative_to(REPO_ROOT)}")
    else:
        print(blob)
    for k, v in res.atoms.items():
        print(f"  {k}: {len(v)} atoms")
    if res.errors:
        print(f"  errors: {len(res.errors)}")
        for e in res.errors:
            print(f"    - {e}")
