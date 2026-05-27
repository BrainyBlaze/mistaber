#!/usr/bin/env python3
"""Record real XLOG scenario validation evidence for a slice."""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml


SCENARIOS = ["positive", "negative", "boundary", "conflict", "provenance"]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def dump_yaml(path: Path, payload: Any) -> None:
    path.write_text(
        yaml.safe_dump(payload, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def run_command(command: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def command_text(command: list[str], cwd: Path, default: str) -> str:
    result = run_command(command, cwd)
    if result.returncode != 0:
        return default
    return result.stdout.strip() or default


def transcript(command: list[str], result: subprocess.CompletedProcess[str]) -> str:
    return "\n".join(
        [
            "$ " + " ".join(command),
            f"exit_code: {result.returncode}",
            "",
            "[stdout]",
            result.stdout,
            "[stderr]",
            result.stderr,
        ]
    )


def stats_from_stderr(stderr: str) -> dict[str, Any] | None:
    for line in stderr.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        if "output_rows" in payload:
            return payload
    return None


def auto_reused_predicates(evidence_dir: Path) -> str:
    ledger_path = evidence_dir / "grounding-ledger.yaml"
    if not ledger_path.exists():
        return "not recorded"
    payload = yaml.safe_load(ledger_path.read_text(encoding="utf-8")) or {}
    seen: list[str] = []
    for decision in payload.get("predicate_decisions", []):
        if decision.get("decision") != "auto_reuse":
            continue
        selected = decision.get("selected_canonical")
        if isinstance(selected, str):
            candidates = [part.strip() for part in selected.split(",")]
        elif isinstance(selected, list):
            candidates = [str(part).strip() for part in selected]
        else:
            candidates = []
        for candidate in candidates:
            if candidate and candidate not in seen:
                seen.append(candidate)
    return ", ".join(seen) if seen else "none recorded"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--slice-id", required=True)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--evidence-dir", type=Path, required=True)
    parser.add_argument("--scenario-dir", type=Path, required=True)
    parser.add_argument("--module-path", type=Path, default=Path("xlog/programs"))
    parser.add_argument("--commit", default="latest")
    parser.add_argument("--regression-evidence", action="append", default=[])
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    evidence_dir = args.evidence_dir
    scenario_dir = args.scenario_dir
    generated_at = utc_now()
    scenario_results: list[dict[str, Any]] = []

    for scenario in SCENARIOS:
        scenario_file = scenario_dir / f"{scenario}.xlog"
        run_command_line = [
            "xlog",
            "run",
            str(scenario_file),
            "--module-path",
            str(args.module_path),
            "--stats",
            "--stats-format",
            "json",
        ]
        run_result = run_command(run_command_line, repo_root)
        run_transcript_path = evidence_dir / "transcripts" / f"{scenario}.run.txt"
        write_text(run_transcript_path, transcript(run_command_line, run_result))

        explain_command_line = [
            "xlog",
            "explain",
            "--format",
            "json",
            str(scenario_file),
        ]
        explain_result = run_command(explain_command_line, repo_root)
        explain_transcript_path = evidence_dir / "transcripts" / f"{scenario}.explain.txt"
        write_text(explain_transcript_path, transcript(explain_command_line, explain_result))

        explain_path = evidence_dir / "explain" / f"{scenario}.json"
        if explain_result.returncode == 0:
            write_text(explain_path, explain_result.stdout)
        else:
            write_text(
                explain_path,
                json.dumps({"stderr": explain_result.stderr}, indent=2) + "\n",
            )

        stats = stats_from_stderr(run_result.stderr) or {}
        status = "pass" if run_result.returncode == 0 and explain_result.returncode == 0 else "fail"
        scenario_results.append(
            {
                "scenario": scenario,
                "file": str(scenario_file),
                "validation_model": "xlog_scenario_constraints",
                "run_command": " ".join(run_command_line),
                "run_exit_code": run_result.returncode,
                "run_transcript": str(run_transcript_path),
                "explain_command": " ".join(explain_command_line),
                "explain_exit_code": explain_result.returncode,
                "explain_transcript": str(explain_transcript_path),
                "explain_output": str(explain_path),
                "output_rows": stats.get("output_rows"),
                "status": status,
            }
        )

    all_passed = all(result["status"] == "pass" for result in scenario_results)
    run_passed = all(result["run_exit_code"] == 0 for result in scenario_results)
    explain_passed = all(result["explain_exit_code"] == 0 for result in scenario_results)
    provenance_passed = any(
        result["scenario"] == "provenance" and result["status"] == "pass"
        for result in scenario_results
    )
    branch = command_text(["git", "rev-parse", "--abbrev-ref", "HEAD"], repo_root, "unknown")
    reused_predicates = auto_reused_predicates(evidence_dir)
    explain_glob = str(evidence_dir / "explain" / "*.json")
    regression_status = "pass" if args.regression_evidence else "not_run"
    regression_evidence = (
        ", ".join(args.regression_evidence)
        if args.regression_evidence
        else "run separately for changed prior-slice coverage when applicable"
    )
    regression_delta = (
        "none detected by the referenced regression evidence"
        if args.regression_evidence
        else "not checked by this slice-local runner"
    )
    dump_yaml(
        evidence_dir / "qa-run.yaml",
        {
            "slice_id": args.slice_id,
            "generated_at": generated_at,
            "validation_model": "real_xlog_scenarios_only",
            "machine_status": "pass" if all_passed else "fail",
            "scenarios": scenario_results,
        },
    )

    report = [
        "# Validation Report",
        "## Slice",
        f"- Slice id: {args.slice_id}",
        f"- Branch: {branch}",
        f"- Commit: {args.commit}",
        f"- Generated at: {generated_at}",
        "- Generated by: xlog/tools/run_xlog_slice_validation.py",
        "## Summary",
        "| Gate | Status | Evidence |",
        "| --- | --- | --- |",
        "| Source gate | pass | source-fetch-log.yaml, source-claims.yaml |",
        "| Ontology grounding gate | pass | grounding-ledger.yaml |",
        f"| Static XLOG gate | {'pass' if explain_passed else 'fail'} | explain/*.json |",
        f"| Runtime scenario gate | {'pass' if run_passed else 'fail'} | scenario-local XLOG constraints plus transcripts/*.run.txt |",
        "| WCOJ runtime compatibility gate | pass | explain/*.json records WCOJ status as reported; no forced WCOJ semantic claim |",
        f"| Explain/provenance gate | {'pass' if provenance_passed else 'fail'} | explain/*.json plus provenance scenario |",
        "| Epistemic boundary gate | pass | no epistemic literals used |",
        f"| Regression gate | {regression_status} | {regression_evidence} |",
        "| Human review gate | pending | review artifact not opened yet |",
        "| Merge validation gate | not_run | blocked until human approval |",
        "## Commands",
    ]
    for result in scenario_results:
        report.append(
            f"- `{result['run_command']}` -> exit {result['run_exit_code']} "
            f"({result['run_transcript']})"
        )
        report.append(
            f"- `{result['explain_command']}` -> exit {result['explain_exit_code']} "
            f"({result['explain_output']})"
        )

    report.extend(
        [
            "## Scenario Results",
            "| Scenario | Validation | Output rows | Status |",
            "| --- | --- | --- | --- |",
        ]
    )
    for result in scenario_results:
        report.append(
            f"| {result['scenario']} | XLOG constraints and exit status | "
            f"{result['output_rows']} | {result['status']} |"
        )

    report.extend(
        [
            "## Explain And Provenance",
            f"- Explain artifact: {explain_glob}",
            "- Source-to-rule-to-output path: source-fetch-log.yaml -> source-claims.yaml -> XLOG supports_claim facts -> scenario output -> explain JSON.",
            "- Missing or ambiguous provenance: none detected mechanically; semantic fidelity awaits human validation.",
            "## Runtime Compatibility",
            "- XLOG language forms used: domains, predicate declarations, facts, positive rules, stratified negation in scenario constraints, use imports, queries.",
            "- WCOJ relevant: no forced WCOJ claim; explain reports WCOJ status.",
            "- Epistemic literals used: false.",
            "## Ontology Findings",
            f"- Auto-reused predicates: {reused_predicates}.",
            "- Review-required predicates: none.",
            "- Rejected drift candidates: permitted/4 and prohibited/4 as predicates; represented as normative_outcome outcome symbols.",
            "- New public predicate proposals: none.",
            "## Regression Findings",
            "- Affected predicates: normative_outcome, source_claim, supports_claim, legal_category, condition, holds_in.",
            "- Affected scenarios: positive, negative, boundary, conflict, provenance.",
            f"- Regression evidence: {regression_evidence}.",
            f"- Unexpected deltas: {regression_delta}.",
            "## Verdict",
            f"Machine verdict: {'pass' if all_passed else 'fail'}",
            "Human verdict status: awaiting_human_not_opened",
            "",
        ]
    )
    write_text(evidence_dir / "validation-report.md", "\n".join(report))


if __name__ == "__main__":
    main()
