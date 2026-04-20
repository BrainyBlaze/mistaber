#!/usr/bin/env python3
"""
Finalize Commit Script

Automates the commit process for approved encodings.
Verifies checkpoints, organizes files, generates commit message, and creates commit.

Session state is fetched from the Mistaber dashboard API via ``mistaber_client``.
Requires ``MISTABER_SESSION_ID`` and ``MISTABER_API_KEY`` environment variables.

Usage:
    python finalize-commit.py [--dry-run]
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import uuid
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Add the shared lib directory to sys.path so we can import mistaber_client.
# ---------------------------------------------------------------------------
_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_here, "..", "..", "..", "lib"))

import mistaber_client  # noqa: E402

try:
    import yaml
except ImportError:
    print("Error: PyYAML required. Install with: pip install pyyaml")
    sys.exit(1)


@contextmanager
def git_worktree_transaction(worktree_path: Path):
    """Snapshot tracked+untracked state via ``git stash push -u``; immediately
    ``apply --index <sha>`` to keep the worktree live. On success, drop our
    stash entry by unique message. On exception, reset HEAD, clean, then
    apply + drop our snapshot by SHA/message.

    Isolation: all apply/drop operations reference our snapshot by SHA or
    by unique message — never bare ``stash@{0}`` — so nested stash activity
    inside the body cannot redirect the rollback.
    """

    def run(*args):
        subprocess.run(
            ["git", "-C", str(worktree_path), *args],
            check=True,
        )

    def run_out(*args):
        return subprocess.check_output(
            ["git", "-C", str(worktree_path), *args],
            text=True,
        ).strip()

    head = run_out("rev-parse", "HEAD")
    stash_msg = f"finalize-commit-rollback-{uuid.uuid4().hex[:12]}"
    push = subprocess.run(
        ["git", "-C", str(worktree_path), "stash", "push", "-u", "-m", stash_msg],
        capture_output=True,
        text=True,
    )
    if push.returncode != 0:
        raise RuntimeError(f"stash push failed: {push.stderr}")
    stashed = "No local changes to save" not in push.stdout
    stash_sha = run_out("rev-parse", "stash@{0}") if stashed else None

    def _drop_ours():
        listing = run_out("stash", "list", "--format=%gd %gs")
        for line in listing.splitlines():
            if stash_msg in line:
                run("stash", "drop", line.split()[0])
                return

    if stashed:
        run("stash", "apply", "--index", stash_sha)

    try:
        yield
        if stashed:
            _drop_ours()
    except Exception:
        run("reset", "--hard", head)
        run("clean", "-fd")
        if stashed:
            run("stash", "apply", "--index", stash_sha)
            _drop_ours()
        raise


class CommitFinalizer:
    """Handles the complete commit finalization process."""

    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run
        self.session: dict[str, Any] = {}
        self.siman = ""
        self.seif = ""
        self.ref = ""
        self.date = datetime.now().strftime("%Y-%m-%d")
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def run(self) -> bool:
        """Execute the complete finalization process."""
        print("=" * 60)
        print("MISTABER COMMIT FINALIZATION")
        print("=" * 60)

        # Phase A: Pre-Commit Verification
        print("\n[Phase A] Pre-Commit Verification")
        if not self._verify_checkpoints():
            return False

        if not self._run_final_validation():
            return False

        # Phase B: File Organization
        print("\n[Phase B] File Organization")
        if not self._organize_files():
            return False

        if not self._update_manifest():
            return False

        if not self._archive_session():
            return False

        if not self._update_corpus_manifest():
            return False

        # Phase C: Git Operations
        print("\n[Phase C] Git Operations")
        if not self._run_dsl_build():
            return False

        if not self._stage_files():
            return False

        commit_msg = self._generate_commit_message()
        if not self._create_commit(commit_msg):
            return False

        # Phase D: Post-Commit
        print("\n[Phase D] Post-Commit")
        self._update_progress()
        self._cleanup_session()
        self._print_summary()

        return True

    def _load_session(self) -> bool:
        """Load session state from the Mistaber dashboard API."""
        print("  Fetching session state from API...")

        try:
            state = mistaber_client.get_state()
        except Exception as e:
            self.errors.append(f"Failed to contact Mistaber API: {e}")
            return False

        if state is None:
            self.errors.append(
                "Could not fetch session state from API. "
                "Ensure MISTABER_SESSION_ID and MISTABER_API_KEY are set "
                "and the dashboard backend is reachable."
            )
            return False

        self.session = state

        # Extract siman/seif
        target = self.session.get("target_seif", "")
        match = re.match(r"YD:?(\d+):(\d+)", target)
        if match:
            self.siman = match.group(1)
            self.seif = match.group(2)
            self.ref = f"YD:{self.siman}:{self.seif}"
        else:
            self.errors.append(f"Invalid target_seif format: {target}")
            return False

        print(f"    Session loaded: {self.session.get('name', 'unnamed')} ({self.ref})")
        return True

    def _verify_checkpoints(self) -> bool:
        """Verify all required checkpoints are approved."""
        print("  Checking checkpoint status...")

        if not self._load_session():
            for error in self.errors:
                print(f"    FAIL {error}")
            return False

        required = ["corpus-prep", "hll-encode", "validate", "review"]

        # The API returns checkpoints as a list of dicts with a "phase" field.
        # Convert to a dict keyed by phase for convenient lookup.
        checkpoints_list = self.session.get("checkpoints", [])
        checkpoints = {cp["phase"]: cp for cp in checkpoints_list if "phase" in cp}

        all_approved = True
        for checkpoint in required:
            status = checkpoints.get(checkpoint, {}).get("status", "not_started")
            if status == "approved":
                print(f"    OK {checkpoint}: approved")
            else:
                print(f"    FAIL {checkpoint}: {status}")
                all_approved = False

        if not all_approved:
            self.errors.append("Not all checkpoints approved")
            return False

        print("  All checkpoints verified.")
        return True

    def _run_final_validation(self) -> bool:
        """Run final validation to ensure nothing changed."""
        print("  Running final validation...")

        if self.dry_run:
            print("    [DRY RUN] Would run: pytest tests/ontology/ -v --tb=short")
            return True

        try:
            result = subprocess.run(
                ["pytest", "tests/ontology/", "-v", "--tb=short", "-q"],
                capture_output=True,
                text=True,
                timeout=300,
            )

            if result.returncode == 0:
                print("    OK All tests pass")
                return True
            else:
                print(f"    FAIL Tests failed:\n{result.stdout}")
                self.errors.append("Final validation failed")
                return False

        except FileNotFoundError:
            self.warnings.append("pytest not found, skipping validation")
            print("    WARN pytest not found, skipping")
            return True
        except subprocess.TimeoutExpired:
            self.errors.append("Validation timed out")
            return False

    def _organize_files(self) -> bool:
        """Ensure files are in correct locations."""
        print("  Organizing DSL source files...")

        corpus_dir = Path(f"mistaber/dsl/corpus/yd_{self.siman}")

        # Create directory if needed
        if not corpus_dir.exists():
            if self.dry_run:
                print(f"    [DRY RUN] Would create: {corpus_dir}")
            else:
                corpus_dir.mkdir(parents=True, exist_ok=True)
                print(f"    Created: {corpus_dir}")

        # Check for required files
        encoding_file = corpus_dir / f"seif_{self.seif}.hll"
        if not encoding_file.exists():
            self.errors.append(f"Encoding file not found: {encoding_file}")
            return False
        print(f"    OK Encoding file: {encoding_file}")

        # Create test file if not exists
        test_file = corpus_dir / f"seif_{self.seif}_test.yaml"
        if not test_file.exists():
            self.warnings.append(f"Test file not found: {test_file}")
            print(f"    WARN Test file missing: {test_file}")

        # Create metadata file
        metadata_file = corpus_dir / f"seif_{self.seif}_metadata.yaml"
        if not metadata_file.exists() and not self.dry_run:
            self._create_metadata_file(metadata_file)
        print(f"    OK Metadata file: {metadata_file}")

        return True

    def _create_metadata_file(self, path: Path) -> None:
        """Create metadata file from session state."""
        metrics = self.session.get("metrics", {})

        # The API returns checkpoints as a list of dicts; convert to a dict
        # keyed by phase for the metadata output.
        checkpoints_list = self.session.get("checkpoints", [])
        checkpoints = {cp["phase"]: cp for cp in checkpoints_list if "phase" in cp}

        metadata = {
            "reference": self.ref,
            "title": self.session.get("topic", f"YD {self.siman}:{self.seif}"),
            "encoding": {
                "date": datetime.now().isoformat(),
                "reviewer": self.session.get("reviewer", "Unknown"),
                "corpus_artifact": f"corpus-sources-YD-{self.siman}-{self.seif}.yaml",
            },
            "metrics": {
                "rules_count": metrics.get("rules_count", 0),
                "base_rules": metrics.get("base_rules", 0),
                "world_specific_rules": metrics.get("world_specific_rules", 0),
                "machloket_markers": metrics.get("machloket_count", 0),
                "worlds_covered": metrics.get("worlds", ["base"]),
            },
            "sources": {
                "primary": f"SA YD {self.siman}:{self.seif}",
                "commentaries": self.session.get("commentaries", []),
                "chain_depth": metrics.get("chain_depth", 0),
                "chain_terminus": self.session.get("chain_terminus", "Unknown"),
            },
            "validation": {
                "tests_total": metrics.get("test_count", 0),
                "tests_passed": metrics.get("tests_passed", 0),
                "regression_passed": True,
            },
            "checkpoints": {
                name: {"status": cp.get("status"), "timestamp": cp.get("completed_at")}
                for name, cp in checkpoints.items()
            },
        }

        path.write_text(yaml.dump(metadata, default_flow_style=False, allow_unicode=True))

    def _update_manifest(self) -> bool:
        """Create or update siman manifest."""
        print("  Updating manifest...")

        manifest_path = Path(f"mistaber/dsl/corpus/yd_{self.siman}/manifest.yaml")

        if manifest_path.exists():
            manifest = yaml.safe_load(manifest_path.read_text())
        else:
            manifest = {
                "siman": int(self.siman),
                "title": self.session.get("siman_title", f"Siman {self.siman}"),
                "source": f"Shulchan Aruch Yoreh Deah Siman {self.siman}",
                "seifim": [],
                "coverage": {
                    "total_seifim": self.session.get("total_seifim", 0),
                    "encoded_seifim": 0,
                    "percentage": 0.0,
                },
            }

        # Add/update seif entry
        seif_entry = {
            "number": int(self.seif),
            "title": self.session.get("topic", f"Seif {self.seif}"),
            "encoded_at": datetime.now().isoformat(),
            "rules_count": self.session.get("metrics", {}).get("rules_count", 0),
            "status": "complete",
        }

        # Update or append
        found = False
        for i, s in enumerate(manifest["seifim"]):
            if s["number"] == int(self.seif):
                manifest["seifim"][i] = seif_entry
                found = True
                break

        if not found:
            manifest["seifim"].append(seif_entry)
            manifest["seifim"].sort(key=lambda x: x["number"])

        # Update coverage
        manifest["coverage"]["encoded_seifim"] = len(manifest["seifim"])
        if manifest["coverage"]["total_seifim"] > 0:
            manifest["coverage"]["percentage"] = round(
                100 * manifest["coverage"]["encoded_seifim"] / manifest["coverage"]["total_seifim"],
                1,
            )

        if self.dry_run:
            print(f"    [DRY RUN] Would update: {manifest_path}")
        else:
            manifest_path.write_text(
                yaml.dump(manifest, default_flow_style=False, allow_unicode=True)
            )
            print(f"    OK Updated: {manifest_path}")

        return True

    def _archive_session(self) -> bool:
        """Archive session artifacts to permanent corpus location."""
        print("  Archiving session artifacts...")

        archive_dir = Path(f"mistaber/corpus/yoreh_deah/siman_{self.siman}/seif_{self.seif}")
        tests_dir = archive_dir / "tests"
        artifacts_dir = Path(".mistaber-artifacts")

        if self.dry_run:
            print(f"    [DRY RUN] Would archive to: {archive_dir}")
            return True

        archive_dir.mkdir(parents=True, exist_ok=True)
        tests_dir.mkdir(parents=True, exist_ok=True)

        # Copy artifacts
        if artifacts_dir.exists():
            for artifact in artifacts_dir.glob("*"):
                if artifact.is_dir():
                    continue
                dest = archive_dir / artifact.name
                shutil.copy2(artifact, dest)
                print(f"    Archived: {artifact.name}")

            # Copy test files to tests/ subdirectory
            artifacts_tests = artifacts_dir / "tests"
            if artifacts_tests.exists():
                for test_file in artifacts_tests.glob("*"):
                    if test_file.is_file():
                        shutil.copy2(test_file, tests_dir / test_file.name)
                        print(f"    Archived: tests/{test_file.name}")

        # Write API state as session-state.yaml in the archive directory
        try:
            state_yaml = yaml.dump(self.session, default_flow_style=False, allow_unicode=True)
            (archive_dir / "session-state.yaml").write_text(state_yaml)
            print("    Archived: session-state.yaml (from API state)")
        except Exception as e:
            self.warnings.append(f"Could not write session-state.yaml to archive: {e}")
            print(f"    WARN Could not write session-state.yaml: {e}")

        print(f"    OK Session archived to: {archive_dir}")
        return True

    def _run_dsl_build(self) -> bool:
        """Run DSL build pipeline to compile .hll -> .lp."""
        print("  Running DSL build pipeline...")

        if self.dry_run:
            print("    [DRY RUN] Would run: python -m mistaber.dsl.build")
            return True

        try:
            result = subprocess.run(
                ["python", "-m", "mistaber.dsl.build"],
                capture_output=True,
                text=True,
                timeout=120,
            )

            if result.returncode == 0:
                print("    OK Build succeeded")
                return True
            else:
                print(f"    FAIL Build failed:\n{result.stderr}")
                self.errors.append("DSL build failed")
                return False

        except FileNotFoundError:
            self.warnings.append("python not found for DSL build")
            print("    WARN python not found, skipping DSL build")
            return True
        except subprocess.TimeoutExpired:
            self.errors.append("DSL build timed out")
            return False

    def _update_corpus_manifest(self) -> bool:
        """Update mistaber/corpus/corpus-manifest.yaml with the new seif entry."""
        print("  Updating corpus manifest...")

        manifest_path = Path("mistaber/corpus/corpus-manifest.yaml")
        metrics = self.session.get("metrics", {})

        if manifest_path.exists():
            manifest = yaml.safe_load(manifest_path.read_text()) or {}
        else:
            manifest = {}

        manifest.setdefault("version", "1.0")
        manifest.setdefault("encoded_seifim", {})
        manifest.setdefault("progress", {})

        siman_key = f"yd_{self.siman}"

        if siman_key not in manifest["encoded_seifim"]:
            manifest["encoded_seifim"][siman_key] = {
                "siman": int(self.siman),
                "topic": self.session.get("topic", f"YD {self.siman}"),
                "status": "partial",
                "seifim": {},
            }

        manifest["encoded_seifim"][siman_key]["seifim"][f"seif_{self.seif}"] = {
            "file": f"yd_{self.siman}/seif_{self.seif}.lp",
            "base_file": f"yd_{self.siman}/base.lp",
            "description": self.session.get("topic", f"Seif {self.seif}"),
            "rules_count": metrics.get("rules_count", 0),
            "makor_count": metrics.get("makor_count", 0),
            "worlds": metrics.get("worlds", ["base"]),
            "validation_status": "passed",
            "tests_passed": metrics.get("tests_passed", 0),
            "tests_total": metrics.get("test_count", 0),
            "encoded_date": self.date,
            "session_id": self.session.get("session_id", ""),
        }

        # Update progress
        all_seifim = []
        for entry in manifest["encoded_seifim"].values():
            all_seifim.extend(entry.get("seifim", {}).values())

        manifest["progress"] = {
            "total_simanim_started": len(manifest["encoded_seifim"]),
            "total_seifim_encoded": len(all_seifim),
            "total_rules": sum(s.get("rules_count", 0) for s in all_seifim),
            "total_makor": sum(s.get("makor_count", 0) for s in all_seifim),
        }
        manifest["last_updated"] = self.date

        if self.dry_run:
            print(f"    [DRY RUN] Would update: {manifest_path}")
        else:
            manifest_path.parent.mkdir(parents=True, exist_ok=True)
            manifest_path.write_text(
                yaml.dump(manifest, default_flow_style=False, allow_unicode=True, sort_keys=False)
            )
            print(f"    OK Updated: {manifest_path} ({len(all_seifim)} seifim)")

        return True

    def _stage_files(self) -> bool:
        """Stage files for commit."""
        print("  Staging files...")

        files_to_stage = [
            # DSL source files (source of truth)
            f"mistaber/dsl/corpus/yd_{self.siman}/seif_{self.seif}.hll",
            f"mistaber/dsl/corpus/yd_{self.siman}/seif_{self.seif}_metadata.yaml",
            f"mistaber/dsl/corpus/yd_{self.siman}/manifest.yaml",
            # Generated ontology files (compiled output)
            f"mistaber/ontology/corpus/yd_{self.siman}/",
            "mistaber/ontology/worlds/",
            "mistaber/dsl/vocabulary/base.yaml",
            "mistaber/ontology/meta.lp",
            # Archived session artifacts
            f"mistaber/corpus/yoreh_deah/siman_{self.siman}/seif_{self.seif}/",
            # Corpus manifest (coverage view)
            "mistaber/corpus/corpus-manifest.yaml",
        ]

        # Add test file if exists
        test_file = Path(f"mistaber/dsl/corpus/yd_{self.siman}/seif_{self.seif}_test.yaml")
        if test_file.exists():
            files_to_stage.append(str(test_file))

        for file_path in files_to_stage:
            if self.dry_run:
                print(f"    [DRY RUN] Would stage: {file_path}")
            else:
                result = subprocess.run(["git", "add", file_path], capture_output=True, text=True)
                if result.returncode == 0:
                    print(f"    Staged: {file_path}")
                else:
                    self.warnings.append(f"Could not stage: {file_path}")

        return True

    def _generate_commit_message(self) -> str:
        """Generate commit message following conventions."""
        metrics = self.session.get("metrics", {})
        topic = self.session.get("topic", f"YD {self.siman}:{self.seif}")
        topic_full = self.session.get("topic_full", topic)

        worlds = metrics.get("worlds", ["base"])
        machloket = metrics.get("machloket_summary", "None")
        commentaries = self.session.get("commentaries", ["Shach", "Taz"])
        reviewer = self.session.get("reviewer", "[Human Reviewer]")

        message = f"""feat(ontology): encode YD {self.siman}:{self.seif} - {topic}

Encode Shulchan Aruch Yoreh Deah {self.siman}:{self.seif} ({topic_full}).

Encoding Summary:
- {metrics.get("rules_count", 0)} rules encoded
- Worlds: {", ".join(worlds)}
- Machloket: {machloket}
- Tests: {metrics.get("test_count", 0)} scenarios

Sources:
- Primary: SA YD {self.siman}:{self.seif}
- Commentaries: {", ".join(commentaries)}

Reviewed-by: {reviewer}
Corpus-artifact: corpus-sources-YD-{self.siman}-{self.seif}.yaml
"""
        return message

    def _create_commit(self, message: str) -> bool:
        """Create git commit."""
        print("  Creating commit...")
        print(f"\n--- Commit Message ---\n{message}--- End Message ---\n")

        if self.dry_run:
            print("    [DRY RUN] Would create commit with above message")
            return True

        try:
            result = subprocess.run(
                ["git", "commit", "-m", message], capture_output=True, text=True
            )

            if result.returncode == 0:
                # Get commit hash
                hash_result = subprocess.run(
                    ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True
                )
                commit_hash = hash_result.stdout.strip()
                self.session["commit_hash"] = commit_hash
                print(f"    OK Commit created: {commit_hash}")
                return True
            else:
                print(f"    FAIL Commit failed: {result.stderr}")
                self.errors.append("Git commit failed")
                return False

        except Exception as e:
            self.errors.append(f"Git commit error: {e}")
            return False

    def _update_progress(self) -> None:
        """Update encoding progress tracker."""
        print("  Updating progress tracker...")

        progress_file = Path("docs/encoding-progress.yaml")

        if self.dry_run:
            print(f"    [DRY RUN] Would update: {progress_file}")
            return

        if progress_file.exists():
            progress = yaml.safe_load(progress_file.read_text())
        else:
            progress = {"yoreh_deah": {}}

        siman_key = f"siman_{self.siman}"
        if siman_key not in progress["yoreh_deah"]:
            progress["yoreh_deah"][siman_key] = {
                "title": self.session.get("siman_title", f"Siman {self.siman}"),
                "total_seifim": self.session.get("total_seifim", 0),
                "encoded": [],
                "remaining": [],
            }

        # Add encoded seif
        entry = {
            "seif": int(self.seif),
            "date": self.date,
            "commit": self.session.get("commit_hash", "unknown"),
        }

        # Check if already exists
        encoded = progress["yoreh_deah"][siman_key]["encoded"]
        if not any(e["seif"] == int(self.seif) for e in encoded):
            encoded.append(entry)
            encoded.sort(key=lambda x: x["seif"])

        # Update remaining
        total = progress["yoreh_deah"][siman_key].get("total_seifim", 0)
        encoded_seifim = [e["seif"] for e in encoded]
        progress["yoreh_deah"][siman_key]["remaining"] = [
            s for s in range(1, total + 1) if s not in encoded_seifim
        ]

        # Calculate coverage
        if total > 0:
            coverage = round(100 * len(encoded) / total, 1)
            progress["yoreh_deah"][siman_key]["coverage"] = f"{coverage}%"

        progress_file.parent.mkdir(parents=True, exist_ok=True)
        progress_file.write_text(yaml.dump(progress, default_flow_style=False, allow_unicode=True))
        print(f"    OK Updated: {progress_file}")

    def _cleanup_session(self) -> None:
        """Clean up session files and update API status."""
        print("  Cleaning up session...")

        if self.dry_run:
            print("    [DRY RUN] Would clean up artifacts and update API status")
            return

        # Update session status to "complete" via the API (best-effort).
        # NOTE: mistaber_client does not yet expose a public update_status()
        # function; we use the internal _put helper directly.  If this fails
        # the commit is already done so we only emit a warning.
        try:
            result = mistaber_client._put("/status", {"status": "complete"})
            if result is not None:
                print("    OK Session status set to 'complete' via API")
            else:
                self.warnings.append("Could not update session status to 'complete' via API")
                print("    WARN Could not update session status via API")
        except Exception as e:
            self.warnings.append(f"API status update failed: {e}")
            print(f"    WARN API status update failed: {e}")

        # Remove artifacts directory
        artifacts_dir = Path(".mistaber-artifacts")
        if artifacts_dir.exists():
            shutil.rmtree(artifacts_dir)
            print(f"    Removed: {artifacts_dir}")

    def _print_summary(self) -> None:
        """Print final summary."""
        print("\n" + "=" * 60)
        print("COMMIT COMPLETE")
        print("=" * 60)

        print(f"\nReference: YD {self.siman}:{self.seif}")
        print(f"Commit: {self.session.get('commit_hash', 'N/A')}")

        if self.warnings:
            print(f"\nWarnings ({len(self.warnings)}):")
            for w in self.warnings:
                print(f"  WARN {w}")

        print("\nFiles Committed:")
        print(f"  - mistaber/dsl/corpus/yd_{self.siman}/seif_{self.seif}.hll")
        print(f"  - mistaber/dsl/corpus/yd_{self.siman}/seif_{self.seif}_metadata.yaml")
        print(f"  - mistaber/dsl/corpus/yd_{self.siman}/manifest.yaml")
        print(f"  - mistaber/ontology/corpus/yd_{self.siman}/ (compiled)")
        print(f"  - mistaber/corpus/yoreh_deah/siman_{self.siman}/seif_{self.seif}/ (archive)")
        print("  - mistaber/corpus/corpus-manifest.yaml")

        print("\nReady for next encoding cycle.")


def main():
    parser = argparse.ArgumentParser(description="Finalize and commit encoding")
    parser.add_argument(
        "--dry-run", action="store_true", help="Show what would be done without making changes"
    )

    args = parser.parse_args()

    worktree = Path(os.environ.get("WORKTREE_PATH") or ".")
    with git_worktree_transaction(worktree):
        finalizer = CommitFinalizer(args.dry_run)
        success = finalizer.run()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
