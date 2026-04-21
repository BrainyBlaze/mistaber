"""Regression tests for the audit report generator's consistency checker.

Pins review 2026-04-21 finding 1: the generator's `--strict` mode must
fail when the snapshot carries `unsupported` entries but the ledger
has no `artifact-mismatch` row acknowledging them.
"""

from __future__ import annotations

from tools.lean_audit.generate_report import _check_cross_reference


def _make_ledger(statuses: list[str]) -> list[dict]:
    """Build a minimal ledger with one entry per status."""
    return [
        {
            "id": f"test.{i}",
            "source_form": "test",
            "source_ref": "test",
            "formal_target": "",
            "classes": [],
            "status": s,
            "repair_note": "",
        }
        for i, s in enumerate(statuses)
    ]


def test_unsupported_without_mismatch_entry_is_reported() -> None:
    """If snapshot.unsupported is non-empty but no ledger entry has
    status=artifact-mismatch, that is a contract violation and must
    appear in the errors list."""
    ledger = _make_ledger(["proved", "underspecified"])
    lean_rows: list[dict] = []
    snapshot = {"unsupported": ["some_line.lp:42:mystery(foo)."]}

    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    contract_errs = [e for e in errs if "contract violation" in e]
    assert contract_errs, (
        f"expected a contract-violation error when unsupported is non-empty "
        f"and no artifact-mismatch row exists; got: {errs}"
    )


def test_unsupported_with_mismatch_entry_is_accepted() -> None:
    """If at least one ledger entry is artifact-mismatch, an unsupported
    snapshot is acknowledged — no contract violation."""
    ledger = _make_ledger(["proved", "artifact-mismatch"])
    lean_rows: list[dict] = []
    snapshot = {"unsupported": ["some_line.lp:42:mystery(foo)."]}

    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    contract_errs = [e for e in errs if "contract violation" in e]
    assert not contract_errs, f"expected NO contract-violation error; got: {contract_errs}"


def test_empty_unsupported_needs_no_mismatch_entry() -> None:
    """When the snapshot carries zero unsupported entries, the absence
    of an artifact-mismatch ledger row is fine."""
    ledger = _make_ledger(["proved", "underspecified"])
    lean_rows: list[dict] = []
    snapshot = {"unsupported": []}

    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    contract_errs = [e for e in errs if "contract violation" in e]
    assert not contract_errs, (
        f"empty unsupported list must not trigger contract violation; got: {contract_errs}"
    )


def test_missing_snapshot_is_flagged_in_strict() -> None:
    """If the snapshot isn't present, --strict cannot enforce the
    unsupported contract; the check function must surface this."""
    ledger = _make_ledger(["proved"])
    lean_rows: list[dict] = []

    errs = _check_cross_reference(ledger, lean_rows, snapshot=None)
    missing_errs = [e for e in errs if "snapshot not found" in e]
    assert missing_errs, f"expected a 'snapshot not found' error when snapshot is None; got: {errs}"
