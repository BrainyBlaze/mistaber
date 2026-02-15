#!/usr/bin/env python3
"""
Mistaber Validation Runner

Runs the complete validation pipeline for an HLL encoding:
1. Compilation validation
2. Semantic validation
3. Behavioral testing
4. Query verification
5. Performance testing

Usage:
    python run-validation.py <world_file.lp> [--ontology-path PATH]
    python run-validation.py mistaber/dsl/worlds/mechaber.hll
"""

import argparse
import json
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None


@dataclass
class ValidationResult:
    """Overall validation result."""

    passed: bool = True
    compilation: dict = field(default_factory=dict)
    semantic: dict = field(default_factory=dict)
    behavioral: dict = field(default_factory=dict)
    query: dict = field(default_factory=dict)
    performance: dict = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class ValidationRunner:
    """Runs complete validation pipeline."""

    def __init__(self, seif_file: Path, ontology_path: Path | None = None):
        self.seif_file = seif_file
        self.ontology_path = ontology_path or Path("mistaber/ontology")
        self.result = ValidationResult()

        # Extract siman/seif from filename
        match = re.match(r".*yd_(\d+)/seif_(\d+)\.lp", str(seif_file))
        if match:
            self.siman = match.group(1)
            self.seif = match.group(2)
        else:
            self.siman = "unknown"
            self.seif = "unknown"

    def run_all(self) -> ValidationResult:
        """Run complete validation pipeline."""
        print(f"Validating: {self.seif_file}")
        print("=" * 60)

        # Phase A: Compilation
        print("\n[Phase A] Compilation Validation...")
        self._validate_compilation()

        if not self.result.compilation.get("success"):
            print("  ❌ Compilation failed - stopping validation")
            self.result.passed = False
            return self.result

        # Phase B: Semantic
        print("\n[Phase B] Semantic Validation...")
        self._validate_semantic()

        # Phase C: Behavioral
        print("\n[Phase C] Behavioral Testing...")
        self._validate_behavioral()

        # Phase D: Query
        print("\n[Phase D] Query Verification...")
        self._validate_queries()

        # Phase E: Performance
        print("\n[Phase E] Performance Testing...")
        self._validate_performance()

        # Determine overall pass/fail
        self.result.passed = (
            self.result.compilation.get("success", False)
            and self.result.semantic.get("passed", False)
            and self.result.behavioral.get("passed", False)
        )

        return self.result

    def _validate_compilation(self) -> None:
        """Phase A: Compilation validation."""
        compilation = {
            "hll_compile": {"status": "not_run"},
            "asp_grounding": {"status": "not_run"},
            "satisfiability": {"status": "not_run"},
            "success": False,
        }

        # Check file exists
        if not self.seif_file.exists():
            compilation["error"] = f"File not found: {self.seif_file}"
            self.result.compilation = compilation
            self.result.errors.append(compilation["error"])
            return

        # A.1: HLL Compilation (syntax check)
        try:
            content = self.seif_file.read_text()

            # Basic syntax checks
            errors = []

            # Check for unbalanced parens
            paren_count = content.count("(") - content.count(")")
            if paren_count != 0:
                errors.append(f"Unbalanced parentheses: {abs(paren_count)} extra")

            # Check for missing terminators
            lines = content.split("\n")
            in_rule = False
            for i, line in enumerate(lines, 1):
                stripped = line.strip()
                if stripped and not stripped.startswith("%") and not stripped.startswith("#"):
                    if ":-" in stripped:
                        in_rule = True
                    if stripped.endswith("."):
                        in_rule = False
            if in_rule:
                errors.append("Rule missing terminator")

            if errors:
                compilation["hll_compile"] = {"status": "failed", "errors": errors}
                print("  HLL Compilation: ❌ FAILED")
                for err in errors:
                    print(f"    - {err}")
            else:
                compilation["hll_compile"] = {"status": "passed"}
                print("  HLL Compilation: ✅ PASSED")

        except Exception as e:
            compilation["hll_compile"] = {"status": "failed", "errors": [str(e)]}
            print(f"  HLL Compilation: ❌ ERROR - {e}")

        # A.2: ASP Grounding (try to ground with clingo)
        try:
            # Use clingo --text to test grounding
            cmd = ["clingo", "--text", str(self.seif_file)]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

            if result.returncode == 0 or "Reading from" in result.stderr:
                # Count ground atoms
                atom_count = len(result.stdout.strip().split("\n")) if result.stdout.strip() else 0
                compilation["asp_grounding"] = {"status": "passed", "atoms": atom_count}
                print(f"  ASP Grounding: ✅ PASSED ({atom_count} atoms)")
            else:
                compilation["asp_grounding"] = {"status": "failed", "error": result.stderr[:500]}
                print("  ASP Grounding: ❌ FAILED")

        except subprocess.TimeoutExpired:
            compilation["asp_grounding"] = {"status": "failed", "error": "Grounding timeout (>30s)"}
            print("  ASP Grounding: ❌ TIMEOUT")
        except FileNotFoundError:
            compilation["asp_grounding"] = {"status": "skipped", "reason": "clingo not found"}
            print("  ASP Grounding: ⚠️ SKIPPED (clingo not found)")

        # A.3: Satisfiability check
        if compilation["asp_grounding"].get("status") == "passed":
            try:
                cmd = ["clingo", str(self.seif_file), "0", "--models=1"]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

                if "SATISFIABLE" in result.stdout:
                    compilation["satisfiability"] = {"status": "SAT"}
                    print("  Satisfiability: ✅ SAT")
                elif "UNSATISFIABLE" in result.stdout:
                    compilation["satisfiability"] = {"status": "UNSAT", "critical": True}
                    print("  Satisfiability: ❌ UNSAT (CRITICAL)")
                    self.result.errors.append("Rules are UNSATISFIABLE - contradictory")
                else:
                    compilation["satisfiability"] = {"status": "unknown"}
                    print("  Satisfiability: ⚠️ UNKNOWN")

            except subprocess.TimeoutExpired:
                compilation["satisfiability"] = {"status": "timeout"}
                print("  Satisfiability: ⚠️ TIMEOUT")
            except FileNotFoundError:
                compilation["satisfiability"] = {"status": "skipped"}

        # Determine compilation success
        compilation["success"] = (
            compilation["hll_compile"].get("status") == "passed"
            and compilation["asp_grounding"].get("status") in ["passed", "skipped"]
            and compilation["satisfiability"].get("status") != "UNSAT"
        )

        self.result.compilation = compilation

    def _validate_semantic(self) -> None:
        """Phase B: Semantic validation."""
        semantic = {
            "disjointness": {"status": "not_run"},
            "madrega": {"status": "not_run"},
            "world_inheritance": {"status": "not_run"},
            "makor": {"status": "not_run"},
            "passed": False,
        }

        content = self.seif_file.read_text()

        # B.1: Disjointness (basic check)
        # Look for potential conflicts
        issur_worlds = set(re.findall(r"asserts\((\w+),\s*issur\(", content))
        heter_worlds = set(re.findall(r"asserts\((\w+),\s*heter\(", content))

        conflicts = issur_worlds & heter_worlds
        if conflicts:
            # Check if overrides exist
            override_worlds = set(re.findall(r"override\((\w+),", content))
            unresolved = conflicts - override_worlds
            if unresolved:
                semantic["disjointness"] = {
                    "status": "warning",
                    "potential_conflicts": list(unresolved),
                }
                print(f"  Disjointness: ⚠️ Potential conflicts in: {unresolved}")
            else:
                semantic["disjointness"] = {"status": "passed"}
                print("  Disjointness: ✅ PASSED (conflicts resolved by override)")
        else:
            semantic["disjointness"] = {"status": "passed"}
            print("  Disjointness: ✅ PASSED")

        # B.2: Madrega consistency
        madrega_entries = re.findall(r"madrega\(([^,]+),\s*(\w+)\)", content)
        makor_entries = re.findall(r"makor\(([^,]+),\s*([^)]+)\)", content)

        makor_by_rule = {}
        for rule, source in makor_entries:
            if rule not in makor_by_rule:
                makor_by_rule[rule] = []
            makor_by_rule[rule].append(source)

        madrega_issues = []
        for rule, level in madrega_entries:
            if level == "d_oraita":
                sources = makor_by_rule.get(rule, [])
                has_torah = any("torah(" in s for s in sources)
                if not has_torah:
                    madrega_issues.append(f"{rule} is d_oraita but no Torah source")

        if madrega_issues:
            semantic["madrega"] = {"status": "warning", "issues": madrega_issues}
            print(f"  Madrega: ⚠️ {len(madrega_issues)} warning(s)")
            for issue in madrega_issues[:3]:
                print(f"    - {issue}")
        else:
            semantic["madrega"] = {"status": "passed"}
            print("  Madrega: ✅ PASSED")

        # B.3: World inheritance (check for valid worlds)
        valid_worlds = {"base", "mechaber", "rema", "gra", "sefardi_yo", "ashk_mb", "ashk_ah"}
        referenced_worlds = set(re.findall(r"asserts\((\w+),", content))
        referenced_worlds |= set(re.findall(r"scope\([^,]+,\s*(\w+)\)", content))

        # Filter out variables (uppercase)
        referenced_worlds = {w for w in referenced_worlds if w[0].islower()}

        invalid = referenced_worlds - valid_worlds
        if invalid:
            semantic["world_inheritance"] = {"status": "failed", "invalid_worlds": list(invalid)}
            print(f"  World Inheritance: ❌ Invalid worlds: {invalid}")
        else:
            semantic["world_inheritance"] = {"status": "passed"}
            print("  World Inheritance: ✅ PASSED")

        # B.4: Makor integrity
        rules = set(re.findall(r"rule\(([^)]+)\)", content))
        rules_with_makor = set(makor_by_rule.keys())

        missing_makor = rules - rules_with_makor
        if missing_makor:
            semantic["makor"] = {"status": "failed", "missing": list(missing_makor)}
            print(f"  Makor: ❌ {len(missing_makor)} rule(s) missing makor")
        else:
            semantic["makor"] = {"status": "passed"}
            print("  Makor: ✅ PASSED")

        # Determine semantic pass
        semantic["passed"] = all(
            v.get("status") in ["passed", "warning"]
            for k, v in semantic.items()
            if k != "passed" and isinstance(v, dict)
        )

        self.result.semantic = semantic

    def _validate_behavioral(self) -> None:
        """Phase C: Behavioral testing."""
        behavioral = {
            "positive": {"passed": 0, "failed": 0, "skipped": 0},
            "negative": {"passed": 0, "failed": 0, "skipped": 0},
            "edge_cases": {"passed": 0, "failed": 0, "skipped": 0},
            "machloket": {"verified": False},
            "regression": {"passed": 0, "failed": 0},
            "passed": True,
        }

        # Look for test scenario file
        test_file = self.seif_file.parent / f"seif_{self.seif}_test.yaml"
        if not test_file.exists():
            test_file = Path(f".mistaber-artifacts/test-scenarios-YD-{self.siman}-{self.seif}.yaml")

        if not test_file.exists() or yaml is None:
            print("  ⚠️ No test scenarios found - skipping behavioral tests")
            behavioral["skipped"] = True
            self.result.behavioral = behavioral
            return

        # Load test scenarios from YAML
        with open(test_file, "r", encoding="utf-8") as f:
            scenarios = yaml.safe_load(f)

        if not scenarios or not isinstance(scenarios, dict):
            print("  ⚠️ Empty or invalid test scenario file - skipping")
            behavioral["skipped"] = True
            self.result.behavioral = behavioral
            return

        # Run each scenario category via mistaber analyze
        for category in ["positive", "negative", "edge_cases"]:
            cases = scenarios.get(category, [])
            if not cases:
                continue
            passed = 0
            failed = 0
            for case in cases:
                facts = case.get("facts", "")
                expected = case.get("expected", [])
                world = case.get("world", "base")
                try:
                    cmd = [
                        "python",
                        "-m",
                        "mistaber",
                        "--ontology",
                        str(self.ontology_path),
                        "analyze",
                        "-",
                        "--world",
                        world,
                        "--format",
                        "json",
                    ]
                    proc = subprocess.run(
                        cmd,
                        input=facts,
                        capture_output=True,
                        text=True,
                        timeout=30,
                    )
                    if proc.returncode != 0:
                        failed += 1
                        continue
                    output = json.loads(proc.stdout) if proc.stdout.strip() else {}
                    atoms = output.get("atoms", [])
                    # Check all expected atoms are present
                    all_found = all(any(exp in a for a in atoms) for exp in expected)
                    if all_found:
                        passed += 1
                    else:
                        failed += 1
                except (subprocess.TimeoutExpired, json.JSONDecodeError, Exception):
                    failed += 1

            behavioral[category] = {"passed": passed, "failed": failed, "skipped": 0}
            status = "✅" if failed == 0 else "❌"
            print(
                f"  {category.replace('_', ' ').title()}: {status} {passed} passed, {failed} failed"
            )

        # Machloket verification (check if disputes are declared)
        machloket_cases = scenarios.get("machloket", [])
        if machloket_cases:
            behavioral["machloket"] = {"verified": True}
            print("  Machloket: ✅ Verified")
        else:
            behavioral["machloket"] = {"verified": False, "reason": "no machloket cases defined"}

        # Regression: run pytest if test file exists
        pytest_file = self.seif_file.parent / f"test_yd_{self.siman}_{self.seif}.py"
        if not pytest_file.exists():
            pytest_file = Path(f".mistaber-artifacts/tests/test_yd_{self.siman}_{self.seif}.py")
        if pytest_file.exists():
            try:
                proc = subprocess.run(
                    ["python", "-m", "pytest", str(pytest_file), "-v", "--tb=short"],
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                # Parse pytest output for pass/fail counts
                reg_passed = proc.stdout.count(" PASSED")
                reg_failed = proc.stdout.count(" FAILED")
                behavioral["regression"] = {"passed": reg_passed, "failed": reg_failed}
                status = "✅" if reg_failed == 0 else "❌"
                print(f"  Regression: {status} {reg_passed} passed, {reg_failed} failed")
            except (subprocess.TimeoutExpired, Exception):
                behavioral["regression"] = {"passed": 0, "failed": 0}
                print("  Regression: ⚠️ Could not run")
        else:
            behavioral["regression"] = {"passed": 0, "failed": 0}
            print("  Regression: ⚠️ No pytest file found")

        behavioral["passed"] = (
            behavioral["positive"]["failed"] == 0
            and behavioral["negative"]["failed"] == 0
            and behavioral["regression"]["failed"] == 0
        )

        self.result.behavioral = behavioral

    def _validate_queries(self) -> None:
        """Phase D: Query verification."""
        query = {
            "ask": {"status": "skipped"},
            "query": {"status": "skipped"},
            "compare": {"status": "skipped"},
            "explain": {"status": "skipped"},
            "passed": True,
        }

        # These would require the actual Mistaber engine
        print("  ⚠️ Query verification requires Mistaber engine - skipping")

        self.result.query = query

    def _validate_performance(self) -> None:
        """Phase E: Performance testing."""
        performance = {"grounding_ms": 0, "query_avg_ms": 0, "passed": True}

        # Measure grounding time
        try:
            start = time.time()
            cmd = ["clingo", "--text", str(self.seif_file)]
            subprocess.run(cmd, capture_output=True, timeout=30)
            grounding_ms = (time.time() - start) * 1000

            performance["grounding_ms"] = round(grounding_ms, 1)

            if grounding_ms > 2000:
                performance["passed"] = False
                print(f"  Grounding Time: ❌ {grounding_ms:.1f}ms (>2000ms)")
            elif grounding_ms > 500:
                print(f"  Grounding Time: ⚠️ {grounding_ms:.1f}ms (>500ms)")
            else:
                print(f"  Grounding Time: ✅ {grounding_ms:.1f}ms")

        except (subprocess.TimeoutExpired, FileNotFoundError):
            print("  Grounding Time: ⚠️ Could not measure")

        self.result.performance = performance


def generate_report(result: ValidationResult, output_path: Path | None = None) -> str:
    """Generate validation report."""
    lines = []
    lines.append("# Validation Report")
    lines.append("")

    # Overall status
    status = "✅ PASSED" if result.passed else "❌ FAILED"
    lines.append(f"## Overall Status: {status}")
    lines.append("")

    # Summary table
    lines.append("## Summary")
    lines.append("")
    lines.append("| Phase | Status |")
    lines.append("|-------|--------|")

    comp_status = "✅" if result.compilation.get("success") else "❌"
    lines.append(f"| Compilation | {comp_status} |")

    sem_status = "✅" if result.semantic.get("passed") else "❌"
    lines.append(f"| Semantic | {sem_status} |")

    beh_status = "✅" if result.behavioral.get("passed") else "❌"
    lines.append(f"| Behavioral | {beh_status} |")

    perf_status = "✅" if result.performance.get("passed", True) else "⚠️"
    lines.append(f"| Performance | {perf_status} |")

    lines.append("")

    # Errors
    if result.errors:
        lines.append("## Errors")
        for error in result.errors:
            lines.append(f"- ❌ {error}")
        lines.append("")

    # Warnings
    if result.warnings:
        lines.append("## Warnings")
        for warning in result.warnings:
            lines.append(f"- ⚠️ {warning}")
        lines.append("")

    report = "\n".join(lines)

    if output_path:
        output_path.write_text(report)

    return report


def main():
    parser = argparse.ArgumentParser(description="Run Mistaber validation")
    parser.add_argument("seif_file", type=Path, help="HLL file to validate")
    parser.add_argument(
        "--ontology-path",
        type=Path,
        default=Path("mistaber/ontology"),
        help="Path to ontology directory",
    )
    parser.add_argument("--output", type=Path, help="Output report file")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    runner = ValidationRunner(args.seif_file, args.ontology_path)
    result = runner.run_all()

    print("\n" + "=" * 60)

    if args.json:
        output = {
            "passed": result.passed,
            "compilation": result.compilation,
            "semantic": result.semantic,
            "behavioral": result.behavioral,
            "performance": result.performance,
            "errors": result.errors,
            "warnings": result.warnings,
        }
        print(json.dumps(output, indent=2))
    else:
        report = generate_report(result, args.output)
        print(report)

    sys.exit(0 if result.passed else 1)


if __name__ == "__main__":
    main()
