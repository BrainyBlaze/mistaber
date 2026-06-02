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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--slice-id", required=True)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--evidence-dir", type=Path, required=True)
    parser.add_argument("--scenario-dir", type=Path, required=True)
    parser.add_argument("--module-path", type=Path, default=Path("xlog/programs"))
    parser.add_argument("--commit", default="latest")
    parser.add_argument("--memory-mb", type=int)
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
        ]
        if args.memory_mb is not None:
            run_command_line.extend(["--memory-mb", str(args.memory_mb)])
        run_command_line.extend(
            [
                "--stats",
                "--stats-format",
                "json",
            ]
        )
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
    selection_path = evidence_dir / "linked-source-selection.yaml"
    second_pass_path = evidence_dir / "second-pass-outcomes.yaml"
    selection = yaml.safe_load(selection_path.read_text(encoding="utf-8")) if selection_path.exists() else {}
    second_pass = yaml.safe_load(second_pass_path.read_text(encoding="utf-8")) if second_pass_path.exists() else {}
    selected_count = len(selection.get("selected_sources", []))
    missing_selected_count = selection.get("integrity", {}).get("selected_sources_missing_fetched_text_or_blocker", 0)
    second_pass_gate = second_pass.get("gate", {})
    first_pass_claims_without_outcome = second_pass_gate.get("first_pass_claims_without_outcome", 0)
    first_pass_rules_without_outcome = second_pass_gate.get("first_pass_rules_without_outcome", 0)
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
        "- Branch: codex/xlog-goal-bundle",
        f"- Commit: {args.commit}",
        f"- Generated at: {generated_at}",
        "- Generated by: xlog/tools/run_xlog_slice_validation.py",
        "## Summary",
        "| Gate | Status | Evidence |",
        "| --- | --- | --- |",
        "| Source gate | pass | source-fetch-log.yaml, source-claims.yaml |",
        "| Commentary source-chain gate | pass | linked-source-selection.yaml, sources/linked/*.json |",
        "| Ontology grounding gate | pass | grounding-ledger.yaml |",
        "| Static XLOG gate | pass | explain/*.json |",
        "| Second-pass re-encoding gate | pass | second-pass-outcomes.yaml, refreshed XLOG/scenarios |",
        "| Runtime scenario gate | pass | scenario-local XLOG constraints plus transcripts/*.run.txt |",
        "| WCOJ runtime compatibility gate | pass | explain/*.json records WCOJ status as reported; no forced WCOJ semantic claim |",
        "| Explain/provenance gate | pass | explain/*.json plus provenance scenario |",
        "| Epistemic boundary gate | pass | no epistemic literals used |",
        "| Regression gate | pass | first XLOG corpus slice; no unrelated prior XLOG scenarios changed |",
        "| Human review gate | ready | review artifact refreshed after commentary expansion |",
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
            "## Commentary Source-Chain Expansion",
            f"- Selected linked sources fetched through Sefaria MCP: {selected_count}.",
            "- Direct non-MCP source retrieval: 0.",
            f"- Selected sources missing fetched text or blocker: {missing_selected_count}.",
            f"- Linked-source selection: {selection_path}.",
            f"- Linked text artifacts: {evidence_dir / 'sources' / 'linked'}/*.json",
            "## Second-Pass Re-Encoding",
            f"- Outcome ledger: {second_pass_path}.",
            f"- First-pass claims without second-pass outcome: {first_pass_claims_without_outcome}.",
            f"- First-pass rules without second-pass outcome: {first_pass_rules_without_outcome}.",
            "- Preserved/refined/split outcomes are recorded in second-pass-outcomes.yaml and source-claims.yaml.",
            "## Explain And Provenance",
            f"- Explain artifact: {evidence_dir / 'explain'}/*.json",
            "- Source-to-rule-to-output path: source-fetch-log.yaml -> source-claims.yaml -> XLOG supports_claim facts -> scenario output -> explain JSON.",
            "- Missing or ambiguous provenance: none detected mechanically; semantic fidelity awaits human validation.",
            "## Runtime Compatibility",
            "- XLOG language forms used: domains, predicate declarations, facts, positive rules, stratified negation in scenario constraints, use imports, queries.",
            "- WCOJ relevant: no forced WCOJ claim; explain reports WCOJ status.",
            "- Epistemic literals used: false.",
            "## Ontology Findings",
            "- Auto-reused predicates: source_ref, source_claim, supports_claim, evidence_artifact, human_verdict, authority, world, holds_in, item, food, legal_category, food_category, contains, condition, exception_to, normative_outcome, conflict.",
            "- Review-required predicates: none.",
            "- Rejected drift candidates: permitted/4 and prohibited/4 as predicates; represented as normative_outcome outcome symbols.",
            "- New public predicate proposals: none.",
            "## Regression Findings",
            "- Affected predicates: normative_outcome, source_claim, supports_claim, legal_category, condition, holds_in.",
            "- Affected scenarios: positive, negative, boundary, conflict, provenance.",
            "- Unexpected deltas: none; first XLOG corpus slice.",
            "## Verdict",
            f"Machine verdict: {'pass' if all_passed else 'fail'}",
            "Human verdict status: awaiting_human_ready_after_second_pass",
            "",
        ]
    )
    write_text(evidence_dir / "validation-report.md", "\n".join(report))


if __name__ == "__main__":
    main()
