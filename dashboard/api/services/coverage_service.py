"""Coverage service for tracking encoding progress.

This service provides:
- Overall encoding progress across Shulchan Aruch
- Section-level breakdown (by chelek, siman)
- Quality metrics computed from real data
- Timeline and activity tracking

All metrics are computed from actual corpus, test, and session data.
No hardcoded or estimated values.
"""

import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from dashboard.api.services.artifact_service import ArtifactService
from dashboard.api.services.session_service import SessionService

logger = logging.getLogger(__name__)


# Shulchan Aruch Yoreh De'ah seif counts per siman.
# These are the actual seif counts from the Shulchan Aruch text.
# Source: Mechon Mamre / Sefaria canonical editions.
YD_SEIFIM_PER_SIMAN: Dict[int, int] = {
    # Dam (65-68)
    65: 9, 66: 9, 67: 6, 68: 25,
    # Melicha (69-78)
    69: 20, 70: 7, 71: 3, 72: 8, 73: 6, 74: 6, 75: 8, 76: 5, 77: 2, 78: 5,
    # Basar Bechalav (87-97)
    87: 11, 88: 2, 89: 4, 90: 2, 91: 8, 92: 8, 93: 3, 94: 7, 95: 5, 96: 5, 97: 4,
    # Taaruvot (98-111)
    98: 12, 99: 7, 100: 2, 101: 8, 102: 4, 103: 7, 104: 3, 105: 15,
    106: 7, 107: 3, 108: 4, 109: 4, 110: 9, 111: 4,
}

# Section definitions with siman ranges
YD_SECTIONS = {
    "basar_bechalav": {
        "name": "Basar Bechalav",
        "name_hebrew": "בשר בחלב",
        "simanim": list(range(87, 98)),
    },
    "melicha": {
        "name": "Melicha",
        "name_hebrew": "מליחה",
        "simanim": list(range(69, 79)),
    },
    "taaruvot": {
        "name": "Taaruvot",
        "name_hebrew": "תערובות",
        "simanim": list(range(98, 112)),
    },
    "dam": {
        "name": "Dam",
        "name_hebrew": "דם",
        "simanim": list(range(65, 69)),
    },
}

# Status definitions
STATUS_APPROVED = "approved"
STATUS_IN_REVIEW = "in_review"
STATUS_IN_PROGRESS = "in_progress"
STATUS_QUEUED = "queued"
STATUS_NOT_STARTED = "not_started"


def _get_seifim_for_siman(siman: int) -> int:
    """Get the actual seif count for a siman from the canonical data.

    Args:
        siman: Siman number

    Returns:
        Number of seifim in this siman
    """
    return YD_SEIFIM_PER_SIMAN.get(siman, 0)


def _get_section_seif_total(section_id: str) -> int:
    """Get total seif count for a section from canonical data.

    Args:
        section_id: Section identifier

    Returns:
        Total seifim in the section
    """
    section = YD_SECTIONS.get(section_id)
    if not section:
        return 0
    return sum(_get_seifim_for_siman(s) for s in section["simanim"])


class CoverageService:
    """Service for tracking encoding coverage and progress."""

    def __init__(
        self,
        artifact_service: Optional[ArtifactService] = None,
        session_service: Optional[SessionService] = None,
        test_path: Optional[Path] = None,
    ):
        """Initialize coverage service.

        Args:
            artifact_service: Service for artifact data
            session_service: Service for session data
            test_path: Path to test scenario directory
        """
        self._artifact_service = artifact_service
        self._session_service = session_service
        self._test_path = test_path

    def _get_encoded_refs(self) -> List[str]:
        """Get list of encoded references from artifact service.

        Returns:
            List of reference strings like "YD 87:3"
        """
        if not self._artifact_service:
            return []
        try:
            refs = self._artifact_service.list_corpus_references()
            return [r["reference"] for r in refs]
        except Exception as e:
            logger.warning(f"Failed to get corpus refs: {e}")
            return []

    def _get_sessions(self) -> List[Dict[str, Any]]:
        """Get all sessions from session service.

        Returns:
            List of session dicts
        """
        if not self._session_service:
            return []
        try:
            return self._session_service.list_sessions()
        except Exception as e:
            logger.warning(f"Failed to list sessions: {e}")
            return []

    def _count_tests_for_reference(self, reference: str) -> int:
        """Count test scenarios that cover a given reference.

        Scans the test directory for YAML files that reference this encoding.

        Args:
            reference: Reference string (e.g., "YD 87")

        Returns:
            Number of tests found for this reference
        """
        if not self._test_path or not self._test_path.exists():
            return 0

        count = 0
        # Normalize: "YD 87" -> "yd_87", "YD 87:3" -> "yd_87"
        normalized = reference.lower().replace(" ", "_").split(":")[0]

        for yaml_file in self._test_path.glob("*.yaml"):
            try:
                # Check if filename matches reference
                if normalized in yaml_file.stem.lower():
                    import yaml
                    with open(yaml_file, "r", encoding="utf-8") as f:
                        data = yaml.safe_load(f)
                    if data:
                        test_list = data.get("tests", []) if isinstance(data, dict) else data
                        if isinstance(test_list, list):
                            count += len(test_list)
                else:
                    # Also check inside the file for reference field
                    import yaml
                    with open(yaml_file, "r", encoding="utf-8") as f:
                        data = yaml.safe_load(f)
                    if data:
                        test_list = data.get("tests", []) if isinstance(data, dict) else data
                        if isinstance(test_list, list):
                            for test in test_list:
                                if isinstance(test, dict):
                                    test_ref = test.get("reference", "")
                                    if normalized in test_ref.lower().replace(" ", "_"):
                                        count += 1
            except Exception as e:
                logger.debug(f"Error scanning test file {yaml_file}: {e}")

        return count

    def _count_total_tests(self) -> int:
        """Count total test scenarios across all files.

        Returns:
            Total number of tests
        """
        if not self._test_path or not self._test_path.exists():
            return 0

        total = 0
        for yaml_file in self._test_path.glob("*.yaml"):
            try:
                import yaml
                with open(yaml_file, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                if data:
                    test_list = data.get("tests", []) if isinstance(data, dict) else data
                    if isinstance(test_list, list):
                        total += len(test_list)
            except Exception as e:
                logger.debug(f"Error counting tests in {yaml_file}: {e}")

        return total

    def _count_machloket_in_encoding(self, reference: str) -> int:
        """Count machloket predicates in an encoding.

        Scans LP files for machloket/dispute markers.

        Args:
            reference: Reference string

        Returns:
            Number of machloket instances found
        """
        if not self._artifact_service:
            return 0

        try:
            encoding = self._artifact_service.get_encoding(reference)
            if not encoding.get("exists"):
                return 0

            count = 0
            for f in encoding.get("files", []):
                content = f.get("content", "")
                # Count machloket predicates and dispute markers
                count += len(re.findall(r"machloket\s*\(", content))
                count += len(re.findall(r"dispute\s*\(", content))
                # Count world-specific overrides (indicates machloket)
                count += len(re.findall(r"override\s*\(", content))
            return count
        except Exception as e:
            logger.debug(f"Error counting machloket in {reference}: {e}")
            return 0

    def get_overall_progress(self) -> Dict[str, Any]:
        """Get overall encoding progress across all sections.

        Returns:
            Progress dict with counts and percentages
        """
        encoded_refs = self._get_encoded_refs()

        # Count encoded simanim and seifim
        simanim_encoded = set()
        seifim_encoded = len(encoded_refs)

        for ref in encoded_refs:
            parts = ref.replace("YD ", "").split(":")
            if parts:
                try:
                    siman = int(parts[0])
                    simanim_encoded.add(siman)
                except ValueError:
                    pass

        # Calculate totals from canonical seif counts
        total_simanim = sum(len(s["simanim"]) for s in YD_SECTIONS.values())
        total_seifim = sum(
            _get_seifim_for_siman(s)
            for section in YD_SECTIONS.values()
            for s in section["simanim"]
        )

        percent = (seifim_encoded / total_seifim * 100) if total_seifim > 0 else 0

        return {
            "simanim_encoded": len(simanim_encoded),
            "simanim_total": total_simanim,
            "seifim_encoded": seifim_encoded,
            "seifim_total": total_seifim,
            "percent_complete": round(percent, 1),
            "encoded_references": encoded_refs,
        }

    def get_section_progress(self) -> List[Dict[str, Any]]:
        """Get progress broken down by section.

        Returns:
            List of section progress dicts
        """
        encoded_refs = self._get_encoded_refs()

        # Parse refs into siman -> seif counts
        encoded_by_siman: Dict[int, int] = {}
        for ref in encoded_refs:
            parts = ref.replace("YD ", "").split(":")
            if parts:
                try:
                    siman = int(parts[0])
                    encoded_by_siman[siman] = encoded_by_siman.get(siman, 0) + 1
                except ValueError:
                    pass

        sections = []
        for section_id, section_info in YD_SECTIONS.items():
            section_simanim = section_info["simanim"]
            section_seifim = sum(encoded_by_siman.get(s, 0) for s in section_simanim)

            total = _get_section_seif_total(section_id)
            percent = (section_seifim / total * 100) if total > 0 else 0

            sections.append({
                "id": section_id,
                "name": section_info["name"],
                "name_hebrew": section_info["name_hebrew"],
                "siman_range": f"{min(section_simanim)}-{max(section_simanim)}",
                "seifim_encoded": section_seifim,
                "seifim_total": total,
                "percent": round(percent, 1),
            })

        sections.sort(key=lambda s: s["percent"], reverse=True)
        return sections

    def get_siman_details(self, siman: int) -> Dict[str, Any]:
        """Get detailed status for a specific siman.

        Args:
            siman: Siman number (e.g., 87)

        Returns:
            Siman detail dict with seif statuses
        """
        # Get encoded refs for this siman
        encoded_refs: List[Dict[str, Any]] = []
        if self._artifact_service:
            try:
                refs = self._artifact_service.list_corpus_references()
                encoded_refs = [
                    r for r in refs
                    if r["reference"].startswith(f"YD {siman}:")
                ]
            except Exception as e:
                logger.warning(f"Failed to get corpus refs for siman {siman}: {e}")

        # Get sessions for this siman
        sessions: List[Dict[str, Any]] = []
        if self._session_service:
            try:
                all_sessions = self._session_service.list_sessions()
                sessions = [
                    s for s in all_sessions
                    if s["reference"].startswith(f"YD {siman}:")
                ]
            except Exception as e:
                logger.warning(f"Failed to get sessions for siman {siman}: {e}")

        # Build seif status map
        seifim: List[Dict[str, Any]] = []
        encoded_seifim = {r["reference"] for r in encoded_refs}
        session_map = {s["reference"]: s for s in sessions}

        # Use actual seif count from canonical data
        num_seifim = _get_seifim_for_siman(siman)
        if num_seifim == 0:
            # Siman not in our canonical data; show only what we have encoded
            max_seif = max(
                (int(r["reference"].split(":")[1]) for r in encoded_refs
                 if ":" in r["reference"]),
                default=0
            )
            num_seifim = max_seif

        for seif in range(1, num_seifim + 1):
            ref = f"YD {siman}:{seif}"
            is_encoded = ref in encoded_seifim
            session = session_map.get(ref)

            status = STATUS_NOT_STARTED
            if session:
                if session["status"] == "approved":
                    status = STATUS_APPROVED
                elif session["status"] == "rejected":
                    status = STATUS_IN_PROGRESS
                else:
                    status = STATUS_IN_REVIEW
            elif is_encoded:
                status = STATUS_QUEUED

            seifim.append({
                "seif": seif,
                "reference": ref,
                "status": status,
                "has_encoding": is_encoded,
                "session_id": session["id"] if session else None,
            })

        return {
            "siman": siman,
            "chelek": "YD",
            "seifim": seifim,
            "total_seifim": len(seifim),
            "encoded_count": sum(1 for s in seifim if s["has_encoding"]),
            "approved_count": sum(1 for s in seifim if s["status"] == STATUS_APPROVED),
        }

    def get_heatmap_data(self, section: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get heatmap data for all simanim in a section.

        Args:
            section: Optional section filter

        Returns:
            List of siman heatmap data
        """
        if section and section in YD_SECTIONS:
            simanim = YD_SECTIONS[section]["simanim"]
        else:
            simanim = []
            for s in YD_SECTIONS.values():
                simanim.extend(s["simanim"])
            simanim = sorted(set(simanim))

        heatmap = []
        for siman in simanim:
            details = self.get_siman_details(siman)
            heatmap.append({
                "siman": siman,
                "seifim": [
                    {"seif": s["seif"], "status": s["status"]}
                    for s in details["seifim"]
                ],
                "encoded_ratio": (
                    details["encoded_count"] / details["total_seifim"]
                    if details["total_seifim"] > 0 else 0
                ),
                "approved_ratio": (
                    details["approved_count"] / details["total_seifim"]
                    if details["total_seifim"] > 0 else 0
                ),
            })

        return heatmap

    def get_quality_metrics(self) -> Dict[str, Any]:
        """Get quality metrics computed from actual data.

        All values are computed from real corpus, test, and session data.
        No hardcoded or estimated values.

        Returns:
            Quality metrics dict
        """
        progress = self.get_overall_progress()
        sessions = self._get_sessions()
        encoded_refs = progress["encoded_references"]

        # --- Test metrics (computed from actual test files) ---
        total_tests = self._count_total_tests()
        seifim_encoded = progress["seifim_encoded"]

        # Average tests per encoded seif
        avg_tests_per_seif = (
            total_tests / seifim_encoded if seifim_encoded > 0 else 0
        )

        # Test coverage: percentage of encoded seifim that have at least one test
        seifim_with_tests = 0
        for ref in encoded_refs:
            if self._count_tests_for_reference(ref) > 0:
                seifim_with_tests += 1
        test_coverage = (
            (seifim_with_tests / seifim_encoded * 100)
            if seifim_encoded > 0 else 0
        )

        # --- Machloket metrics (computed from LP file analysis) ---
        total_machloket = 0
        for ref in encoded_refs:
            total_machloket += self._count_machloket_in_encoding(ref)
        machloket_per_seif = (
            total_machloket / seifim_encoded if seifim_encoded > 0 else 0
        )

        # --- Review time (computed from session timestamps) ---
        approved_sessions = [s for s in sessions if s["status"] == "approved"]
        review_times_min: List[float] = []
        for session in approved_sessions:
            try:
                created = datetime.fromisoformat(
                    session["created_at"].rstrip("Z")
                )
                updated = datetime.fromisoformat(
                    session["updated_at"].rstrip("Z")
                )
                delta = (updated - created).total_seconds() / 60.0
                if delta > 0:
                    review_times_min.append(delta)
            except (ValueError, KeyError) as e:
                logger.debug(f"Could not parse session timestamps: {e}")

        avg_review_time_min = (
            sum(review_times_min) / len(review_times_min)
            if review_times_min else 0
        )

        # --- Checklist completion (computed from session data) ---
        checklist_scores: List[float] = []
        for session in sessions:
            checklist = session.get("checklist", [])
            if checklist:
                signed = sum(1 for item in checklist if item.get("signed"))
                total = len(checklist)
                checklist_scores.append(signed / total if total > 0 else 0)

        avg_checklist_completion = (
            sum(checklist_scores) / len(checklist_scores) * 100
            if checklist_scores else 0
        )

        return {
            "test_coverage_percent": round(test_coverage, 1),
            "avg_tests_per_seif": round(avg_tests_per_seif, 1),
            "machloket_per_seif": round(machloket_per_seif, 2),
            "avg_review_time_min": round(avg_review_time_min, 1),
            "total_approved": len(approved_sessions),
            "total_in_progress": len(
                [s for s in sessions if s["status"] == "in_progress"]
            ),
            "total_rejected": len(
                [s for s in sessions if s["status"] == "rejected"]
            ),
            "avg_checklist_completion": round(avg_checklist_completion, 1),
        }

    def get_activity_timeline(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get activity timeline for recent days.

        Args:
            days: Number of days to look back

        Returns:
            List of daily activity dicts
        """
        sessions = self._get_sessions()

        # Group sessions by date
        activity_by_date: Dict[str, Dict[str, int]] = {}
        for session in sessions:
            created_date = session.get("created_at", "")[:10]
            updated_date = session.get("updated_at", "")[:10]

            if created_date:
                if created_date not in activity_by_date:
                    activity_by_date[created_date] = {
                        "created": 0, "updated": 0, "approved": 0,
                    }
                activity_by_date[created_date]["created"] += 1

            if session.get("status") == "approved" and updated_date:
                if updated_date not in activity_by_date:
                    activity_by_date[updated_date] = {
                        "created": 0, "updated": 0, "approved": 0,
                    }
                activity_by_date[updated_date]["approved"] += 1

        timeline = [
            {
                "date": date,
                "created": counts["created"],
                "updated": counts["updated"],
                "approved": counts["approved"],
            }
            for date, counts in sorted(activity_by_date.items())
        ]

        return timeline[-days:]
