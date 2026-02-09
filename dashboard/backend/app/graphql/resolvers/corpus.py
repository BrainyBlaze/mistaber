# dashboard/backend/app/graphql/resolvers/corpus.py
"""Resolvers for corpus coverage queries - reads from corpus-manifest.yaml."""

from pathlib import Path
from typing import Optional

import yaml

from app.graphql.types.corpus import (
    CorpusCoverage,
    CorpusProgress,
    CorpusSection,
    EncodedSeif,
)


# Path to the corpus manifest file - find project root dynamically
def _find_corpus_manifest() -> Path:
    """Find corpus-manifest.yaml by traversing up to project root."""
    # Start from this file's directory
    current = Path(__file__).resolve().parent

    # Traverse up looking for the manifest
    for _ in range(10):  # Max 10 levels up
        # Check if we're in a worktree (look for main repo)
        manifest = current / "mistaber" / "ontology" / "corpus" / "corpus-manifest.yaml"
        if manifest.exists():
            return manifest

        # Check parent
        parent = current.parent
        if parent == current:
            break
        current = parent

    # Fallback: check relative to git root via .git file in worktree
    git_file = Path(__file__).resolve().parent
    for _ in range(10):
        git_path = git_file / ".git"
        if git_path.exists():
            if git_path.is_file():
                # Worktree - .git is a file pointing to main repo
                # Parse: "gitdir: /path/to/main/.git/worktrees/name"
                content = git_path.read_text().strip()
                if content.startswith("gitdir:"):
                    main_git = Path(content.split(":", 1)[1].strip())
                    # Go from .git/worktrees/name to main repo
                    main_repo = main_git.parent.parent.parent
                    manifest = (
                        main_repo / "mistaber" / "ontology" / "corpus" / "corpus-manifest.yaml"
                    )
                    if manifest.exists():
                        return manifest
            break
        git_file = git_file.parent

    # Return default path (may not exist)
    return (
        Path(__file__).parent.parent.parent.parent.parent
        / "mistaber"
        / "ontology"
        / "corpus"
        / "corpus-manifest.yaml"
    )


CORPUS_MANIFEST_PATH = _find_corpus_manifest()

# Yoreh De'ah sections definition
YOREH_DEAH_SECTIONS = [
    {"id": "dam", "name": "Dam", "name_hebrew": "דם", "siman_start": 69, "siman_end": 78},
    {
        "id": "melicha",
        "name": "Melicha",
        "name_hebrew": "מליחה",
        "siman_start": 79,
        "siman_end": 86,
    },
    {
        "id": "basar-bechalav",
        "name": "Basar Bechalav",
        "name_hebrew": "בשר בחלב",
        "siman_start": 87,
        "siman_end": 97,
    },
    {
        "id": "taaruvot",
        "name": "Taaruvot",
        "name_hebrew": "תערובות",
        "siman_start": 98,
        "siman_end": 111,
    },
]


def _load_manifest(manifest_path: Optional[Path] = None) -> dict:
    """Load and parse the corpus manifest YAML file."""
    path = manifest_path or CORPUS_MANIFEST_PATH
    if not path.exists():
        return {}

    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _parse_encoded_seifim(manifest: dict) -> list[EncodedSeif]:
    """Parse encoded seifim from manifest data."""
    encoded = manifest.get("encoded_seifim", {})
    result = []

    for key, data in encoded.items():
        siman = data.get("siman", 0)
        seifim = data.get("seifim", {})

        for seif_key, seif_data in seifim.items():
            # Parse seif number from key like "seif_1" or "base"
            seif_num = None
            if seif_key.startswith("seif_"):
                try:
                    seif_num = int(seif_key.split("_")[1])
                except (IndexError, ValueError):
                    pass

            reference = f"YD {siman}" + (f":{seif_num}" if seif_num else "")

            result.append(
                EncodedSeif(
                    reference=reference,
                    siman=siman,
                    seif=seif_num,
                    file=seif_data.get("file", ""),
                    description=seif_data.get("description", ""),
                    status=data.get("status", "unknown"),
                    rules_count=seif_data.get("rules_count"),
                    makor_count=seif_data.get("makor_count"),
                    tests_passed=seif_data.get("tests_passed"),
                    tests_total=seif_data.get("tests_total"),
                    encoded_date=seif_data.get("encoded_date"),
                    session_id=seif_data.get("session_id"),
                )
            )

    return result


def _calculate_section_coverage(section: dict, encoded_seifim: list[EncodedSeif]) -> CorpusSection:
    """Calculate coverage for a single section."""
    siman_start = section["siman_start"]
    siman_end = section["siman_end"]
    total_simanim = siman_end - siman_start + 1

    # Count encoded simanim and seifim in this section
    simanim_with_encoding = set()
    seifim_encoded = 0

    for seif in encoded_seifim:
        if siman_start <= seif.siman <= siman_end:
            simanim_with_encoding.add(seif.siman)
            if seif.seif is not None:
                seifim_encoded += 1

    encoded_simanim = len(simanim_with_encoding)

    # Estimate total seifim (rough average of 10 per siman)
    estimated_total_seifim = total_simanim * 10

    percent = (seifim_encoded / estimated_total_seifim * 100) if estimated_total_seifim > 0 else 0.0

    return CorpusSection(
        id=section["id"],
        name=section["name"],
        name_hebrew=section["name_hebrew"],
        siman_range=f"{siman_start}-{siman_end}",
        siman_start=siman_start,
        siman_end=siman_end,
        total_simanim=total_simanim,
        encoded_simanim=encoded_simanim,
        total_seifim=estimated_total_seifim,
        encoded_seifim=seifim_encoded,
        percent=round(percent, 1),
    )


def get_corpus_coverage(worktree_path: Optional[str] = None) -> CorpusCoverage:
    """
    Get corpus coverage data from the manifest file.

    Args:
        worktree_path: Optional worktree path for session-aware lookups

    Returns:
        CorpusCoverage with sections, progress, and encoded seifim
    """
    manifest_path = (
        Path(worktree_path) / "mistaber" / "ontology" / "corpus" / "corpus-manifest.yaml"
        if worktree_path
        else None
    )
    manifest = _load_manifest(manifest_path)

    # Parse basic info
    version = manifest.get("version", "unknown")
    last_updated = manifest.get("last_updated", "unknown")

    # Parse progress
    progress_data = manifest.get("progress", {})
    total_seifim = progress_data.get("total_seifim_encoded", 0)

    # Parse encoded seifim
    encoded_seifim = _parse_encoded_seifim(manifest)

    # Calculate section coverage (needed for progress)
    sections = [
        _calculate_section_coverage(section, encoded_seifim) for section in YOREH_DEAH_SECTIONS
    ]

    # Derive total from sections instead of hardcoding
    estimated_total = sum(s.total_seifim for s in sections)
    percent_complete = (total_seifim / estimated_total * 100) if estimated_total > 0 else 0.0

    progress = CorpusProgress(
        total_simanim_started=progress_data.get("total_simanim_started", 0),
        total_seifim_encoded=total_seifim,
        total_rules=progress_data.get("total_rules", 0),
        total_makor=progress_data.get("total_makor", 0),
        percent_complete=round(percent_complete, 2),
    )

    return CorpusCoverage(
        version=version,
        last_updated=last_updated,
        progress=progress,
        sections=sections,
        encoded_seifim=encoded_seifim,
    )
