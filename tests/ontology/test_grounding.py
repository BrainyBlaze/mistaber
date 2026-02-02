"""Smoke tests that ontology + core engine LP modules parse and ground.

This catches load-bearing syntax errors early (e.g. a stray `:- .`).
"""

import re
from pathlib import Path

import pytest

try:
    import clingo

    CLINGO_AVAILABLE = True
except ImportError:  # pragma: no cover - optional dependency in some envs
    CLINGO_AVAILABLE = False


PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_DIR = PROJECT_ROOT / "mistaber" / "ontology"
ENGINE_DIR = PROJECT_ROOT / "mistaber" / "engine"


class TestOntologyGrounding:
    def test_no_empty_body_rule_syntax(self) -> None:
        # This is a very small but high-signal sanity check that runs even when
        # clingo isn't installed in the test environment.
        #
        # Example of a known-bad form:
        #   implies_issur(achiila, hanaah) :- .
        bad = re.compile(r"\)\s*:-\s*\.")

        lp_files: list[Path] = []
        for lp_dir in ("schema", "base", "worlds"):
            lp_files.extend(sorted((ONTOLOGY_DIR / lp_dir).glob("*.lp")))

        # Only check clingo-compatible engine modules (preferences.lp is asprin).
        for lp_file in ("safek.lp", "priorities.lp", "interpretations.lp", "policy.lp"):
            lp_files.append(ENGINE_DIR / lp_file)

        offenders: list[str] = []
        for path in lp_files:
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8")
            if bad.search(text):
                offenders.append(str(path))

        assert offenders == [], f"Found suspicious `):- .` syntax in: {offenders}"

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo (python) not installed")
    def test_all_ontology_and_core_engine_modules_ground(self) -> None:
        ctl = clingo.Control(["--warn=none"])

        # Load ontology
        for lp_dir in ("schema", "base", "worlds"):
            dir_path = ONTOLOGY_DIR / lp_dir
            assert dir_path.exists(), f"Missing ontology dir: {dir_path}"
            for lp_file in sorted(dir_path.glob("*.lp")):
                ctl.load(str(lp_file))

        # Load engine modules expected to be clingo-compatible.
        # NOTE: preferences.lp contains asprin directives and is intentionally excluded.
        for lp_file in ("safek.lp", "priorities.lp", "interpretations.lp", "policy.lp"):
            path = ENGINE_DIR / lp_file
            assert path.exists(), f"Missing engine module: {path}"
            ctl.load(str(path))

        # Grounding should succeed without exceptions.
        ctl.ground([("base", [])])
