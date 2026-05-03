"""Engine, ontology, and process health checks for validate-stage infrastructure.

These tests are intentionally infrastructure-focused. They do not grade
human semantic QA artifacts; that remains an interactive agent/user workflow.
"""

from __future__ import annotations

import json
import re
import subprocess
import time
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
import yaml
from click.testing import CliRunner

try:
    import clingo  # noqa: F401

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

from mistaber.cli.main import cli as cli_group
from mistaber.engine.engine import MistaberEngine
from mistaber.engine.external_tools import find_tool

pytestmark = pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ONTOLOGY_PATH = PROJECT_ROOT / "mistaber" / "ontology"
DSL_PATH = PROJECT_ROOT / "mistaber" / "dsl"
VOCAB_PATH = DSL_PATH / "vocabulary" / "base.yaml"
FIXTURE_PATH = PROJECT_ROOT / "tests" / "engine" / "fixtures" / "scenario_canonical.hll"
ALLOWLIST_PATH = PROJECT_ROOT / "tests" / "engine" / "registry_duplicate_allowlist.yaml"

XCLINGO_AVAILABLE = find_tool("xclingo") is not None
requires_xclingo = pytest.mark.skipif(
    not XCLINGO_AVAILABLE,
    reason="xclingo binary not on PATH; cannot verify enriched trace metadata",
)


@dataclass(frozen=True)
class Atom:
    pred: str
    args: tuple[str, ...]


@dataclass(frozen=True)
class Declaration:
    name: str
    signature: tuple[str, ...]
    metadata: dict[str, str]
    path: Path
    line_no: int


@pytest.fixture(scope="module")
def engine() -> MistaberEngine:
    return MistaberEngine(ONTOLOGY_PATH, default_world="base")


@pytest.fixture(scope="module")
def engine_atoms(engine: MistaberEngine) -> set[str]:
    atoms = set(engine.atoms())
    assert atoms
    return atoms


@pytest.fixture(scope="module")
def hll_result(engine: MistaberEngine) -> dict[str, Any]:
    return engine.analyze_hll(FIXTURE_PATH, world="mechaber", explain_top_n=3)


@pytest.fixture(scope="module")
def hll_unfiltered_result(engine: MistaberEngine) -> dict[str, Any]:
    return engine.analyze_hll(
        FIXTURE_PATH,
        world="mechaber",
        explain_top_n=0,
        apply_show_filter=False,
    )


def parse_atom(atom: str) -> Atom:
    if "(" not in atom:
        return Atom(atom, ())
    pred, rest = atom.split("(", 1)
    return Atom(pred, tuple(split_args(rest[:-1])))


def split_args(args: str) -> list[str]:
    out: list[str] = []
    current: list[str] = []
    depth = 0
    in_string = False
    escaped = False
    for ch in args:
        if in_string:
            current.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
            current.append(ch)
            continue
        if ch == "(":
            depth += 1
            current.append(ch)
            continue
        if ch == ")":
            depth -= 1
            current.append(ch)
            continue
        if ch == "," and depth == 0:
            out.append("".join(current).strip())
            current = []
            continue
        current.append(ch)
    if current:
        out.append("".join(current).strip())
    return out


def atoms_by_pred(atoms: set[str] | list[str], pred: str) -> list[Atom]:
    return [parsed for atom in atoms if (parsed := parse_atom(atom)).pred == pred]


META_RE = re.compile(
    r"(?P<key>[A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?P<value>\"[^\"]*\"|true|false|[A-Za-z_][A-Za-z0-9_]*|\[[^\]]*\])"
)
RULE_RE = re.compile(r"@rule\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)")


def load_allowlist() -> dict[str, Any]:
    return yaml.safe_load(ALLOWLIST_PATH.read_text(encoding="utf-8"))


def scan_declarations() -> dict[str, list[Declaration]]:
    declarations: dict[str, list[Declaration]] = defaultdict(list)
    for path in sorted(DSL_PATH.rglob("*.hll")):
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            call = extract_directive_call(line, "@declare")
            if call is None:
                continue
            name, signature_text, rest = parse_declare_call(call)
            signature = tuple(part.strip() for part in signature_text.split(",") if part.strip())
            metadata = {key: value.strip('"') for key, value in META_RE.findall(rest)}
            declarations[name].append(Declaration(name, signature, metadata, path, line_no))
    return declarations


def extract_directive_call(line: str, directive: str) -> str | None:
    start = line.find(directive + "(")
    if start < 0:
        return None
    i = start + len(directive) + 1
    depth = 1
    in_string = False
    escaped = False
    out: list[str] = []
    while i < len(line):
        ch = line[i]
        if in_string:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            out.append(ch)
            i += 1
            continue
        if ch == "(":
            depth += 1
            out.append(ch)
            i += 1
            continue
        if ch == ")":
            depth -= 1
            if depth == 0:
                return "".join(out)
            out.append(ch)
            i += 1
            continue
        out.append(ch)
        i += 1
    return None


def parse_declare_call(call: str) -> tuple[str, str, str]:
    name, rest = call.split(",", 1)
    sig_start = rest.find("[")
    sig_end = rest.find("]", sig_start)
    assert sig_start >= 0 and sig_end >= 0, f"Malformed @declare call: {call}"
    return name.strip(), rest[sig_start + 1 : sig_end], rest[sig_end + 1 :]


def parse_rule_ids() -> dict[str, list[tuple[Path, int]]]:
    rule_ids: dict[str, list[tuple[Path, int]]] = defaultdict(list)
    for path in sorted(DSL_PATH.rglob("*.hll")):
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            probe = line.split("#", 1)[0]
            for rule_id in RULE_RE.findall(probe):
                rule_ids[rule_id].append((path, line_no))
    return rule_ids


class TestEngineDeterministicLoad:
    def test_two_consecutive_loads_produce_same_atom_set(self) -> None:
        first = set(MistaberEngine(ONTOLOGY_PATH).atoms())
        second = set(MistaberEngine(ONTOLOGY_PATH).atoms())
        assert first
        assert first == second


class TestEngineAPISurface:
    def test_public_methods_are_callable_on_known_good_inputs(self, engine: MistaberEngine) -> None:
        assert engine.ask("world(base)") is True
        assert engine.query("world(W)")
        compared = engine.compare("issur(A,F,L)", worlds=["mechaber", "rema"])
        assert set(compared) == {"mechaber", "rema"}

        scenario = "food(api_fixture)."
        analysis = engine.analyze(scenario, world="base")
        assert analysis["world"] == "base"
        assert "food(api_fixture)" in analysis["atoms"]

        explanation = engine.explain("world(base)", world="base")
        assert explanation["atom"] == "world(base)"
        assert "tree" in explanation

        preferred = engine.query_preferred("world(W)")
        assert isinstance(preferred, list)

        complete, missing = engine.check_completeness(
            "is_kosher(api_fixture)", {"food(api_fixture)."}
        )
        assert isinstance(complete, bool)
        assert isinstance(missing, list)


class TestAnalyzeHllCanonical:
    def test_api_returns_filtered_atoms_and_traces(self, hll_result: dict[str, Any]) -> None:
        assert hll_result["world"] == "mechaber"
        assert hll_result["atoms"]
        assert hll_result["show_predicates"] == [
            "holds/2",
            "asserts/2",
            "holds_via/3",
            "holds_via_rule/5",
            "is_beheima_chalav_mixture/1",
        ]
        assert hll_result["explain_traces"]

    def test_show_filter_applied(self, hll_result: dict[str, Any]) -> None:
        allowed = {
            "holds",
            "asserts",
            "holds_via",
            "holds_via_rule",
            "is_beheima_chalav_mixture",
        }
        assert {parse_atom(atom).pred for atom in hll_result["atoms"]} <= allowed

    @requires_xclingo
    def test_metadata_source_is_xclingo_output(self, hll_result: dict[str, Any]) -> None:
        assert hll_result["metadata_source"] == "xclingo_output"

    def test_cli_json_matches_api_atom_set(
        self, engine: MistaberEngine, hll_result: dict[str, Any]
    ) -> None:
        runner = CliRunner()
        result = runner.invoke(
            cli_group,
            [
                "--ontology",
                str(ONTOLOGY_PATH),
                "--format",
                "json",
                "analyze",
                str(FIXTURE_PATH),
                "--world",
                "mechaber",
                "--explain-top-n",
                "0",
            ],
            catch_exceptions=False,
        )
        assert result.exit_code == 0, result.output
        data = json.loads(result.output)
        api = engine.analyze_hll(FIXTURE_PATH, world="mechaber", explain_top_n=0)
        assert set(data["atoms"]) == set(api["atoms"]) == set(hll_result["atoms"])


class TestOntologyBuildHealth:
    def test_dsl_build_exits_cleanly(self) -> None:
        result = subprocess.run(
            ["python3", "-m", "mistaber.dsl.build"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=90,
        )
        assert result.returncode == 0, result.stdout + result.stderr
        combined = (result.stdout + result.stderr).lower()
        assert "traceback" not in combined
        assert "error:" not in combined

    def test_vocabulary_base_yaml_is_parseable(self) -> None:
        data = yaml.safe_load(VOCAB_PATH.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        assert isinstance(data.get("predicates"), list)
        assert isinstance(data.get("sorts"), list)
        assert isinstance(data.get("enumerations"), dict)


class TestRegistryHealth:
    def test_declarations_have_required_human_labels(self) -> None:
        missing: list[str] = []
        for entries in scan_declarations().values():
            for decl in entries:
                if not decl.metadata.get("hebrew") or not decl.metadata.get("english"):
                    rel = decl.path.relative_to(PROJECT_ROOT)
                    missing.append(f"{rel}:{decl.line_no}:{decl.name}")
        assert missing == []

    def test_duplicate_declarations_have_no_signature_conflict_or_unlisted_drift(self) -> None:
        allowlist = load_allowlist()
        globally_allowed_drift = set(allowlist["allowed_metadata_drift"])
        allowed_by_pred = {
            entry["predicate"]: set(entry.get("allowed_metadata_drift", []))
            for entry in allowlist["allowed_compatible_duplicates"]
        }
        declarations = scan_declarations()
        errors: list[str] = []

        for name, entries in declarations.items():
            if len(entries) <= 1:
                continue
            signatures = {entry.signature for entry in entries}
            if len(signatures) != 1:
                errors.append(f"{name}: signature conflict {sorted(signatures)}")
                continue

            metadata_keys = set().union(*(entry.metadata.keys() for entry in entries))
            drift_keys = {
                key
                for key in metadata_keys
                if {entry.metadata.get(key) for entry in entries if key in entry.metadata}
                and len({entry.metadata.get(key) for entry in entries}) > 1
            }
            if not drift_keys:
                continue
            if name not in allowed_by_pred:
                errors.append(f"{name}: metadata drift without allowlist {sorted(drift_keys)}")
                continue
            unknown_drift = drift_keys - globally_allowed_drift
            if unknown_drift:
                errors.append(f"{name}: drift fields not globally allowed {sorted(unknown_drift)}")
            unlisted_drift = drift_keys - allowed_by_pred[name]
            if unlisted_drift:
                errors.append(
                    f"{name}: drift fields not listed for predicate {sorted(unlisted_drift)}"
                )

        assert errors == []

    def test_duplicate_allowlist_entries_are_live(self) -> None:
        declarations = scan_declarations()
        errors: list[str] = []
        for entry in load_allowlist()["allowed_compatible_duplicates"]:
            predicate = entry["predicate"]
            if len(declarations.get(predicate, [])) <= 1:
                errors.append(f"{predicate}: allowlist entry is stale; duplicate no longer exists")
        assert errors == []


class TestNoDuplicateRuleIds:
    def test_rule_ids_are_unique_across_dsl_sources(self) -> None:
        duplicates = {
            rule_id: locations
            for rule_id, locations in parse_rule_ids().items()
            if len(locations) > 1
        }
        assert duplicates == {}


class TestRuleMetadataComplete:
    def test_every_rule_has_scope_and_makor(self, engine_atoms: set[str]) -> None:
        rules = {atom.args[0] for atom in atoms_by_pred(engine_atoms, "rule")}
        scoped = {atom.args[0] for atom in atoms_by_pred(engine_atoms, "scope")}
        sourced = {atom.args[0] for atom in atoms_by_pred(engine_atoms, "makor")}
        assert rules
        assert rules - scoped == set()
        assert rules - sourced == set()

    def test_severity_assertion_rules_have_madrega(
        self, hll_unfiltered_result: dict[str, Any]
    ) -> None:
        atoms = set(hll_unfiltered_result["atoms"])
        rules_with_madrega = {atom.args[0] for atom in atoms_by_pred(atoms, "madrega")}
        severity_rules: set[str] = set()
        for atom in atoms_by_pred(atoms, "asserts_rule"):
            if len(atom.args) != 3:
                continue
            proposition = parse_atom(atom.args[1])
            if proposition.pred in {"issur", "chumra", "forbidden"}:
                severity_rules.add(atom.args[2])
        assert severity_rules
        assert severity_rules - rules_with_madrega == set()


class TestWorldGraphIntegrity:
    def test_world_graph_is_acyclic_and_reaches_base(self, engine_atoms: set[str]) -> None:
        worlds = {atom.args[0] for atom in atoms_by_pred(engine_atoms, "world")}
        parents: dict[str, set[str]] = defaultdict(set)
        for atom in atoms_by_pred(engine_atoms, "accessible"):
            child, parent = atom.args
            parents[child].add(parent)
        assert "base" in worlds
        assert all(
            child in worlds and parent in worlds for child, ps in parents.items() for parent in ps
        )

        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(world: str, path: tuple[str, ...] = ()) -> None:
            assert world not in visiting, "cycle detected: " + " -> ".join((*path, world))
            if world in visited:
                return
            visiting.add(world)
            for parent in parents.get(world, set()):
                visit(parent, (*path, world))
            visiting.remove(world)
            visited.add(world)

        for world in worlds:
            visit(world)

        def reaches_base(world: str, seen: set[str] | None = None) -> bool:
            if world == "base":
                return True
            seen = seen or set()
            if world in seen:
                return False
            seen.add(world)
            return any(reaches_base(parent, seen) for parent in parents.get(world, set()))

        assert {world for world in worlds if not reaches_base(world)} == set()


class TestNoSameWorldIssurHeterContradiction:
    def test_no_same_world_issur_and_heter_for_same_action_and_object(
        self, engine_atoms: set[str]
    ) -> None:
        issur: set[tuple[str, str, str]] = set()
        heter: set[tuple[str, str, str]] = set()
        for atom in atoms_by_pred(engine_atoms, "holds"):
            if len(atom.args) != 2:
                continue
            proposition = parse_atom(atom.args[0])
            world = atom.args[1]
            if proposition.pred == "issur" and len(proposition.args) >= 2:
                issur.add((world, proposition.args[0], proposition.args[1]))
            if proposition.pred == "heter" and len(proposition.args) >= 2:
                heter.add((world, proposition.args[0], proposition.args[1]))
        assert issur & heter == set()


class TestM12AttributionExists:
    def test_every_holds_via_has_dual_rule_attribution(
        self, engine_atoms: set[str], hll_result: dict[str, Any]
    ) -> None:
        atoms = set(hll_result["atoms"])
        rule_atoms = {atom.args[0] for atom in atoms_by_pred(engine_atoms | atoms, "rule")}
        attributed = {
            tuple(atom.args[:3]): atom.args[3:]
            for atom in atoms_by_pred(atoms, "holds_via_rule")
            if len(atom.args) == 5
        }
        missing: list[str] = []
        unresolved_rules: list[str] = []
        bad_first_hop: list[str] = []
        for atom in atoms_by_pred(atoms, "holds_via"):
            key = tuple(atom.args)
            rules = attributed.get(key)
            if rules is None:
                missing.append(f"holds_via({','.join(atom.args)})")
                continue
            immediate_rule, source_rule = rules
            if immediate_rule not in rule_atoms or source_rule not in rule_atoms:
                unresolved_rules.append(f"{key}: immediate={immediate_rule} source={source_rule}")
            if atom.args[0] in {"asserted", "endorsed"} and immediate_rule != source_rule:
                bad_first_hop.append(f"{key}: {immediate_rule} != {source_rule}")

        assert missing == []
        assert unresolved_rules == []
        assert bad_first_hop == []


class TestXclingoTraceCompleteness:
    @requires_xclingo
    def test_traces_have_metadata_from_xclingo_output(self, hll_result: dict[str, Any]) -> None:
        assert hll_result["metadata_source"] == "xclingo_output"
        traces = hll_result["explain_traces"]
        assert traces
        assert all("error" not in trace for trace in traces)
        enriched = [
            trace
            for trace in traces
            if trace["world"]
            and trace["immediate_rule"]
            and trace["source_rule"]
            and trace["madrega"]
            and trace["makor"]
        ]
        assert enriched
        for trace in enriched:
            assert "Immediate rule:" in trace["tree_text"]
            assert "Source rule:" in trace["tree_text"]
            assert "Sources:" in trace["tree_text"]


class TestSafekPolicyInvariants:
    def test_strict_doraita_safek_derives_forbidden(self, engine: MistaberEngine) -> None:
        facts = """
        food(mystery_food).
        potentially_forbidden(mechaber, achiila, mystery_food, ctx_normal).
        madrega_of_safek(mechaber, achiila, mystery_food, ctx_normal, d_oraita).
        """
        atoms = set(engine.analyze(facts, world="mechaber")["atoms"])
        assert "safek(forbidden,mechaber,achiila,mystery_food,ctx_normal)" in atoms
        assert "policy(mechaber,safek_issur,strict)" in atoms
        assert "madrega_of_safek(mechaber,achiila,mystery_food,ctx_normal,d_oraita)" in atoms
        assert "derives(mechaber,forbidden(achiila,mystery_food,ctx_normal))" in atoms


class TestEnginePerformanceBudget:
    @pytest.mark.perf
    def test_query_and_grounding_smoke_budget(self, engine: MistaberEngine) -> None:
        query_times: list[float] = []
        for _ in range(20):
            start = time.perf_counter()
            assert engine.query("world(W)")
            query_times.append(time.perf_counter() - start)
        mean_query_s = sum(query_times) / len(query_times)
        assert mean_query_s < 1.0

        start = time.perf_counter()
        result = engine.analyze("food(perf_fixture).", world="base")
        elapsed_s = time.perf_counter() - start
        assert "food(perf_fixture)" in result["atoms"]
        assert elapsed_s < 5.0
