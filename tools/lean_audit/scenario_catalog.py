"""Pinned scenario catalog for the reflected theorems in the Lean audit.

Design decisions (review 2026-04-21):

* Pinned, not discovered. Scenarios are listed here by explicit
  `scenario_id` + `path` + `world`. Adding a new scenario = editing
  this file (and invalidating the snapshot hash). This keeps the
  reflected paper-level theorems tied to a known fixed catalog.

* Stable worlds. We do not infer the world from file contents. The
  world column is authoritative; if a scenario requires a different
  world, register it as a separate catalog entry.

* IDs are stable even if paths move. Downstream artifacts (snapshot
  JSON, Lean structures, audit report, regression tests) key on
  `scenario_id`, never on the file path.
"""

from __future__ import annotations

import dataclasses
from pathlib import Path


@dataclasses.dataclass(frozen=True)
class ScenarioSpec:
    """A single catalog entry.

    * ``id`` — stable hyphen-lowercase identifier. Never reused across
      scenarios even if one is retired.
    * ``path`` — repository-relative path to the `.hll` source.
    * ``world`` — pinned world name to analyze under.
    * ``description`` — one-line human summary.
    """

    id: str
    path: str
    world: str
    description: str


# The pinned catalog. Every entry below is covered by at least one
# ledger row; adding/removing rows requires updating the ledger in the
# same commit (the generator's strict mode cross-checks).
CATALOG: list[ScenarioSpec] = [
    ScenarioSpec(
        id="yd-87-1-pos-mechaber",
        path="mistaber/corpus/yoreh_deah/siman_87/seif_1/tests/scenario_pos_87_1.hll",
        world="mechaber",
        description="YD 87:1 positive — beef + milk + cooking → d'oraita issur in mechaber.",
    ),
    ScenarioSpec(
        id="yd-87-1-neg-mechaber",
        path="mistaber/corpus/yoreh_deah/siman_87/seif_1/tests/scenario_neg_87_1.hll",
        world="mechaber",
        description="YD 87:1 negative — chicken or pareve components, no d'oraita trigger.",
    ),
    ScenarioSpec(
        id="yd-87-2-pos-mechaber",
        path="mistaber/corpus/yoreh_deah/siman_87/seif_2/tests/scenario_pos_87_2.hll",
        world="mechaber",
        description="YD 87:2 positive — scope expansion of basar-bechalav via mother's milk.",
    ),
    ScenarioSpec(
        id="yd-87-2-neg-mechaber",
        path="mistaber/corpus/yoreh_deah/siman_87/seif_2/tests/scenario_neg_87_2.hll",
        world="mechaber",
        description="YD 87:2 negative — counter-cases the scope expansion does NOT reach.",
    ),
    ScenarioSpec(
        id="yd-87-3-pos-mechaber",
        path="mistaber/corpus/yoreh_deah/siman_87/seif_3/tests/scenario_pos_87_3.hll",
        world="mechaber",
        description="YD 87:3 positive — dag + chalav sakana per Mechaber / pos machloket.",
    ),
    ScenarioSpec(
        id="yd-87-3-pos-rema",
        path="mistaber/corpus/yoreh_deah/siman_87/seif_3/tests/scenario_pos_87_3.hll",
        world="rema",
        description="YD 87:3 positive (rema side) — dag + chalav heter after Rema override.",
    ),
    ScenarioSpec(
        id="yd-87-3-neg-mechaber",
        path="mistaber/corpus/yoreh_deah/siman_87/seif_3/tests/scenario_neg_87_3.hll",
        world="mechaber",
        description="YD 87:3 negative — no fish+dairy sakana when one component absent.",
    ),
    ScenarioSpec(
        id="yd-87-4-pos-safek-mechaber",
        path="mistaber/corpus/yoreh_deah/siman_87/seif_4/tests/scenario_pos_safek_87_4.hll",
        world="mechaber",
        description=(
            "Synthetic safek-positive scenario — unknown food_type + "
            "potentially_forbidden/4 triggers safek(forbidden, ...); "
            "strict policy + d_oraita madrega chains to "
            "derives(forbidden(...)). Milestone 5 §3.5 non-vacuous catalog."
        ),
    ),
]


def catalog_ids() -> list[str]:
    """Sorted list of catalog scenario IDs (for cross-check use)."""
    return sorted(s.id for s in CATALOG)


def path_for(spec: ScenarioSpec, repo_root: Path) -> Path:
    return repo_root / spec.path
