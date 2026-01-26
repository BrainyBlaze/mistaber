"""Regression tracking service.

Persists test results to JSON files on disk and provides comparison
between current results and previous baselines.

Storage layout:
  .mistaber-dashboard/
    regression/
      baselines/
        {reference}.json        # Latest known-good baseline
      history/
        {reference}/
          {ISO-timestamp}.json  # Historical run results
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class RegressionService:
    """Service for tracking test regressions over time."""

    def __init__(self, data_dir: Optional[Path] = None):
        self._data_dir = data_dir or Path.cwd() / ".mistaber-dashboard" / "regression"
        self._baselines_dir = self._data_dir / "baselines"
        self._history_dir = self._data_dir / "history"
        self._baselines_dir.mkdir(parents=True, exist_ok=True)
        self._history_dir.mkdir(parents=True, exist_ok=True)

    def save_results(self, reference: str, results: Dict[str, Any]) -> Dict[str, Any]:
        """Save test results to history."""
        safe_ref = self._safe_name(reference)
        ref_dir = self._history_dir / safe_ref
        ref_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.utcnow().isoformat()
        filename = f"{timestamp.replace(':', '-')}.json"

        record = {
            "reference": reference,
            "timestamp": timestamp,
            "results": results,
        }

        filepath = ref_dir / filename
        filepath.write_text(json.dumps(record, indent=2))
        logger.info(f"Saved test results to {filepath}")

        return {"path": str(filepath), "timestamp": timestamp}

    def save_baseline(self, reference: str, results: Dict[str, Any]) -> Dict[str, Any]:
        """Save results as the known-good baseline."""
        safe_ref = self._safe_name(reference)
        filepath = self._baselines_dir / f"{safe_ref}.json"

        record = {
            "reference": reference,
            "timestamp": datetime.utcnow().isoformat(),
            "results": results,
        }

        filepath.write_text(json.dumps(record, indent=2))
        logger.info(f"Saved baseline to {filepath}")

        return {"path": str(filepath), "timestamp": record["timestamp"]}

    def get_baseline(self, reference: str) -> Optional[Dict[str, Any]]:
        """Get the baseline for a reference."""
        safe_ref = self._safe_name(reference)
        filepath = self._baselines_dir / f"{safe_ref}.json"

        if not filepath.exists():
            return None

        return json.loads(filepath.read_text())

    def get_history(self, reference: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Get historical test results for a reference."""
        safe_ref = self._safe_name(reference)
        ref_dir = self._history_dir / safe_ref

        if not ref_dir.exists():
            return []

        files = sorted(ref_dir.glob("*.json"), reverse=True)[:limit]
        history = []
        for f in files:
            try:
                history.append(json.loads(f.read_text()))
            except Exception as e:
                logger.warning(f"Failed to read history file {f}: {e}")

        return history

    def compare_with_baseline(self, reference: str, current_results: Dict[str, Any]) -> Dict[str, Any]:
        """Compare current results with baseline."""
        baseline = self.get_baseline(reference)

        if not baseline:
            return {
                "has_baseline": False,
                "has_regressions": False,
                "new_failures": [],
                "new_passes": [],
                "unchanged": [],
                "baseline_pass_rate": None,
                "current_pass_rate": current_results.get("pass_rate", 0),
                "message": "No baseline exists. Save current results as baseline.",
            }

        # Build maps: test_id -> passed
        baseline_map: Dict[str, bool] = {}
        for r in baseline.get("results", {}).get("results", []):
            baseline_map[r["test_id"]] = r["passed"]

        current_map: Dict[str, bool] = {}
        for r in current_results.get("results", []):
            current_map[r["test_id"]] = r["passed"]

        new_failures = []
        new_passes = []
        unchanged = []

        for test_id in set(list(baseline_map.keys()) + list(current_map.keys())):
            was_passing = baseline_map.get(test_id)
            now_passing = current_map.get(test_id)

            if was_passing is None or now_passing is None:
                continue  # Test added or removed

            if was_passing and not now_passing:
                new_failures.append(test_id)
            elif not was_passing and now_passing:
                new_passes.append(test_id)
            else:
                unchanged.append(test_id)

        return {
            "has_baseline": True,
            "has_regressions": len(new_failures) > 0,
            "new_failures": new_failures,
            "new_passes": new_passes,
            "unchanged": unchanged,
            "baseline_pass_rate": baseline.get("results", {}).get("pass_rate", 0),
            "current_pass_rate": current_results.get("pass_rate", 0),
            "baseline_timestamp": baseline.get("timestamp"),
        }

    @staticmethod
    def _safe_name(reference: str) -> str:
        """Convert reference to filesystem-safe name."""
        return reference.replace(" ", "_").replace(":", "_").replace("/", "_")
