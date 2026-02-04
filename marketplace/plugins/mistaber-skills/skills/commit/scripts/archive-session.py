#!/usr/bin/env python3
"""
Archive Session Script

Archives encoding session artifacts to the docs/encoding-sessions directory.
Preserves all artifacts for audit trail and future reference.

Reads session state from the Mistaber dashboard API via mistaber_client.

Usage:
    python archive-session.py [--output-dir DIR]
    python archive-session.py --output-dir docs/encoding-sessions
"""

import argparse
import hashlib
import os
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

# Add the shared lib directory to the import path
_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_here, "..", "..", "..", "lib"))
import mistaber_client

try:
    import yaml
except ImportError:
    print("Error: PyYAML required. Install with: pip install pyyaml")
    sys.exit(1)


class SessionArchiver:
    """Archives encoding session artifacts."""

    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.session: dict[str, Any] = {}
        self.siman = ""
        self.seif = ""
        self.date = datetime.now().strftime("%Y-%m-%d")
        self.archive_dir: Path = Path()
        self.manifest: dict[str, Any] = {
            "version": "1.0",
            "archived_at": datetime.now().isoformat(),
            "files": [],
            "checksums": {},
        }

    def archive(self) -> bool:
        """Execute the archive process."""
        print("=" * 60)
        print("MISTABER SESSION ARCHIVER")
        print("=" * 60)

        if not self._load_session():
            return False

        if not self._create_archive_directory():
            return False

        self._archive_session_state()
        self._archive_artifacts()
        self._archive_encoding_file()
        self._generate_archive_manifest()
        self._generate_archive_readme()

        self._print_summary()

        return True

    def _load_session(self) -> bool:
        """Load session state from the dashboard API."""
        print("\n[1] Loading session state from API...")

        try:
            state = mistaber_client.get_state()
        except Exception as e:
            print(f"    ❌ API request failed: {e}")
            return False

        if state is None:
            print("    ❌ Could not retrieve session state from API")
            print("       Check MISTABER_SESSION_ID, MISTABER_API_TOKEN, and API availability")
            return False

        self.session = state

        # Extract siman/seif
        target = self.session.get("target_seif", "")
        match = re.match(r"YD:?(\d+):(\d+)", target)
        if match:
            self.siman = match.group(1)
            self.seif = match.group(2)
        else:
            print(f"    ❌ Invalid target_seif: {target}")
            return False

        print(f"    ✅ Loaded session for YD {self.siman}:{self.seif}")
        return True

    def _create_archive_directory(self) -> bool:
        """Create the archive directory."""
        print("\n[2] Creating archive directory...")

        self.archive_dir = self.output_dir / f"yd_{self.siman}_{self.seif}_{self.date}"

        # Handle existing directory
        if self.archive_dir.exists():
            # Create unique suffix
            suffix = 1
            while self.archive_dir.exists():
                self.archive_dir = (
                    self.output_dir / f"yd_{self.siman}_{self.seif}_{self.date}_{suffix}"
                )
                suffix += 1

        try:
            self.archive_dir.mkdir(parents=True, exist_ok=True)
            print(f"    ✅ Created: {self.archive_dir}")
            return True
        except OSError as e:
            print(f"    ❌ Failed to create directory: {e}")
            return False

    def _archive_session_state(self) -> None:
        """Archive the session state retrieved from the API."""
        print("\n[3] Archiving session state...")

        dest = self.archive_dir / "session-state.yaml"
        dest.write_text(
            yaml.dump(self.session, default_flow_style=False, allow_unicode=True)
        )
        self._add_to_manifest(dest, "Session state snapshot from API")
        print("    ✅ Archived: session-state.yaml")

    def _archive_artifacts(self) -> None:
        """Archive all artifacts from .mistaber-artifacts directory."""
        print("\n[4] Archiving artifacts...")

        artifacts_dir = Path(".mistaber-artifacts")

        if not artifacts_dir.exists():
            print(f"    ⚠️  Artifacts directory not found: {artifacts_dir}")
            return

        # Define expected artifacts and their descriptions
        expected_artifacts = {
            f"corpus-report-YD-{self.siman}-{self.seif}.md": "Corpus preparation report",
            f"corpus-sources-YD-{self.siman}-{self.seif}.yaml": "Structured corpus sources",
            f"corpus-chain-YD-{self.siman}-{self.seif}.mermaid": "Derivation chain diagram",
            f"corpus-questions-YD-{self.siman}-{self.seif}.yaml": "Human review questions",
            f"encoding-report-YD-{self.siman}-{self.seif}.md": "Encoding report",
            f"encoding-mapping-YD-{self.siman}-{self.seif}.yaml": "Statement-to-rule mapping",
            f"encoding-validation-YD-{self.siman}-{self.seif}.yaml": "Pre-validation results",
            f"validation-report-YD-{self.siman}-{self.seif}.md": "Validation report",
            f"validation-results-YD-{self.siman}-{self.seif}.yaml": "Validation results data",
            f"test-scenarios-YD-{self.siman}-{self.seif}.yaml": "Test scenario definitions",
            f"performance-metrics-YD-{self.siman}-{self.seif}.yaml": "Performance metrics",
            f"review-package-YD-{self.siman}-{self.seif}.md": "Final review package",
        }

        archived = 0
        for filename, description in expected_artifacts.items():
            src = artifacts_dir / filename
            if src.exists():
                dest = self.archive_dir / filename
                shutil.copy2(src, dest)
                self._add_to_manifest(dest, description)
                print(f"    ✅ {filename}")
                archived += 1
            else:
                print(f"    ⚠️  Missing: {filename}")

        # Archive any additional files not in expected list
        for src in artifacts_dir.glob("*"):
            if src.name not in expected_artifacts and src.is_file():
                dest = self.archive_dir / src.name
                shutil.copy2(src, dest)
                self._add_to_manifest(dest, "Additional artifact")
                print(f"    ✅ {src.name} (additional)")
                archived += 1

        print(f"\n    Total archived: {archived} files")

    def _archive_encoding_file(self) -> None:
        """Archive the encoding file (copy, original stays in ontology)."""
        print("\n[5] Archiving encoding file...")

        encoding_src = Path(f"mistaber/ontology/corpus/yd_{self.siman}/seif_{self.seif}.lp")

        if encoding_src.exists():
            dest = self.archive_dir / f"seif_{self.seif}.lp"
            shutil.copy2(encoding_src, dest)
            self._add_to_manifest(dest, "HLL encoding file (copy)")
            print(f"    ✅ Archived copy: seif_{self.seif}.lp")
        else:
            print(f"    ⚠️  Encoding file not found: {encoding_src}")

        # Also archive test file if exists
        test_src = Path(f"mistaber/ontology/corpus/yd_{self.siman}/seif_{self.seif}_test.yaml")
        if test_src.exists():
            dest = self.archive_dir / f"seif_{self.seif}_test.yaml"
            shutil.copy2(test_src, dest)
            self._add_to_manifest(dest, "Test scenarios (copy)")
            print(f"    ✅ Archived copy: seif_{self.seif}_test.yaml")

    def _add_to_manifest(self, file_path: Path, description: str) -> None:
        """Add file to archive manifest with checksum."""
        rel_path = file_path.name
        checksum = self._compute_checksum(file_path)

        self.manifest["files"].append(
            {
                "name": rel_path,
                "description": description,
                "size": file_path.stat().st_size,
                "checksum": checksum,
            }
        )
        self.manifest["checksums"][rel_path] = checksum

    def _compute_checksum(self, file_path: Path) -> str:
        """Compute SHA256 checksum of file."""
        sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)
        return sha256.hexdigest()[:16]  # Truncated for readability

    def _generate_archive_manifest(self) -> None:
        """Generate archive manifest file."""
        print("\n[6] Generating archive manifest...")

        # Convert checkpoints list-of-dicts to a dict keyed by phase for the manifest
        checkpoints_list = self.session.get("checkpoints", [])
        checkpoints_dict = {
            cp.get("phase", "unknown"): {
                "status": cp.get("status"),
                "approved_by": cp.get("approved_by"),
                "completed_at": cp.get("completed_at"),
            }
            for cp in checkpoints_list
        }

        # Add session metadata to manifest
        self.manifest["session"] = {
            "reference": f"YD:{self.siman}:{self.seif}",
            "topic": self.session.get("name", "Unknown"),
            "started": self.session.get("started"),
            "completed": datetime.now().isoformat(),
            "checkpoints": checkpoints_dict,
        }

        # Add metrics
        self.manifest["metrics"] = self.session.get("metrics", {})

        manifest_path = self.archive_dir / "MANIFEST.yaml"
        manifest_path.write_text(
            yaml.dump(self.manifest, default_flow_style=False, allow_unicode=True)
        )
        print("    ✅ Created: MANIFEST.yaml")

    def _checkpoints_by_phase(self) -> dict[str, dict]:
        """Convert checkpoints list to a dict keyed by phase name for easy lookup."""
        result: dict[str, dict] = {}
        for cp in self.session.get("checkpoints", []):
            phase = cp.get("phase", "unknown")
            result[phase] = cp
        return result

    def _generate_archive_readme(self) -> None:
        """Generate README for the archive."""
        print("\n[7] Generating archive README...")

        checkpoints = self._checkpoints_by_phase()
        metrics = self.session.get("metrics", {})

        readme = f"""# Encoding Session Archive: YD {self.siman}:{self.seif}

**Archived:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Reference:** Yoreh Deah {self.siman}:{self.seif}
**Topic:** {self.session.get("name", "Unknown")}

## Session Summary

| Phase | Status | Completed At |
|-------|--------|--------------|
| Corpus Preparation | {checkpoints.get("corpus-prep", {}).get("status", "N/A")} | {checkpoints.get("corpus-prep", {}).get("completed_at", "N/A")} |
| HLL Encoding | {checkpoints.get("hll-encode", {}).get("status", "N/A")} | {checkpoints.get("hll-encode", {}).get("completed_at", "N/A")} |
| Validation | {checkpoints.get("validate", {}).get("status", "N/A")} | {checkpoints.get("validate", {}).get("completed_at", "N/A")} |
| Review | {checkpoints.get("review", {}).get("status", "N/A")} | {checkpoints.get("review", {}).get("completed_at", "N/A")} |

## Encoding Metrics

| Metric | Value |
|--------|-------|
| Rules Encoded | {metrics.get("rules_count", "N/A")} |
| Worlds | {", ".join(metrics.get("worlds", ["N/A"]))} |
| Machloket | {metrics.get("machloket_count", 0)} |
| Tests | {metrics.get("test_count", "N/A")} |

## Archived Files

| File | Description |
|------|-------------|
"""
        for f in self.manifest["files"]:
            readme += f"| `{f['name']}` | {f['description']} |\n"

        readme += f"""
## Verification

To verify archive integrity:

```bash
# Check all files exist
cat MANIFEST.yaml | grep "name:" | cut -d: -f2 | while read f; do
    [ -f "$f" ] && echo "✅ $f" || echo "❌ $f MISSING"
done

# Verify checksums
python3 -c "
import yaml
import hashlib
from pathlib import Path

manifest = yaml.safe_load(Path('MANIFEST.yaml').read_text())
for name, expected in manifest['checksums'].items():
    actual = hashlib.sha256(Path(name).read_bytes()).hexdigest()[:16]
    status = '✅' if actual == expected else '❌'
    print(f'{{status}} {{name}}: {{actual}}')
"
```

## Reproduction

To reproduce this encoding session:

1. Use the corpus sources: `corpus-sources-YD-{self.siman}-{self.seif}.yaml`
2. Follow the encoding report: `encoding-report-YD-{self.siman}-{self.seif}.md`
3. Verify with test scenarios: `test-scenarios-YD-{self.siman}-{self.seif}.yaml`

---

*Generated by Mistaber Encoding Pipeline*
"""

        readme_path = self.archive_dir / "README.md"
        readme_path.write_text(readme)
        print("    ✅ Created: README.md")

    def _print_summary(self) -> None:
        """Print archive summary."""
        print("\n" + "=" * 60)
        print("ARCHIVE COMPLETE")
        print("=" * 60)

        print(f"\nArchive Location: {self.archive_dir}")
        print(f"Total Files: {len(self.manifest['files'])}")

        total_size = sum(f["size"] for f in self.manifest["files"])
        if total_size > 1024 * 1024:
            size_str = f"{total_size / (1024 * 1024):.2f} MB"
        elif total_size > 1024:
            size_str = f"{total_size / 1024:.2f} KB"
        else:
            size_str = f"{total_size} bytes"
        print(f"Total Size: {size_str}")

        print("\nArchived Files:")
        for f in self.manifest["files"]:
            print(f"  - {f['name']}")


def main():
    parser = argparse.ArgumentParser(description="Archive encoding session artifacts")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("docs/encoding-sessions"),
        help="Output directory for archives (default: docs/encoding-sessions)",
    )

    args = parser.parse_args()

    archiver = SessionArchiver(args.output_dir)
    success = archiver.archive()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
