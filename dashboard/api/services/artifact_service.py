"""Artifact service for loading corpus files and source texts.

This service provides access to:
- HLL/LP encoding files from the corpus
- Source text references (Hebrew)
- Commentary references (Shach, Taz, etc.)
- Vocabulary definitions
"""

import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

logger = logging.getLogger(__name__)


class ArtifactReference:
    """Reference to a Shulchan Aruch location (Siman:Seif)."""

    def __init__(self, section: str, siman: int, seif: Optional[int] = None):
        """Initialize reference.

        Args:
            section: Section code (yd, oh, eh, cm)
            siman: Siman (chapter) number
            seif: Seif (paragraph) number (optional)
        """
        self.section = section.lower()
        self.siman = siman
        self.seif = seif

    @classmethod
    def parse(cls, ref_str: str) -> "ArtifactReference":
        """Parse reference string like 'YD 87:3' or 'yd_87'.

        Args:
            ref_str: Reference string

        Returns:
            ArtifactReference instance

        Raises:
            ValueError: If reference cannot be parsed
        """
        # Handle formats: "YD 87:3", "yd_87", "YD 87"
        ref_str = ref_str.strip().lower()

        # Pattern: section siman:seif or section_siman
        patterns = [
            r"^(yd|oh|eh|cm)\s*(\d+):(\d+)$",  # YD 87:3
            r"^(yd|oh|eh|cm)\s*(\d+)$",  # YD 87
            r"^(yd|oh|eh|cm)_(\d+)$",  # yd_87
        ]

        for pattern in patterns:
            match = re.match(pattern, ref_str)
            if match:
                groups = match.groups()
                section = groups[0]
                siman = int(groups[1])
                seif = int(groups[2]) if len(groups) > 2 else None
                return cls(section, siman, seif)

        raise ValueError(f"Cannot parse reference: {ref_str}")

    def corpus_path(self) -> str:
        """Get corpus directory path component."""
        return f"{self.section}_{self.siman}"

    def __str__(self) -> str:
        if self.seif:
            return f"{self.section.upper()} {self.siman}:{self.seif}"
        return f"{self.section.upper()} {self.siman}"


class ArtifactService:
    """Service for loading and managing corpus artifacts."""

    def __init__(self, ontology_path: Path):
        """Initialize artifact service.

        Args:
            ontology_path: Path to ontology directory
        """
        self._ontology_path = ontology_path
        self._corpus_path = ontology_path / "corpus"
        self._dsl_path = ontology_path.parent / "dsl"
        self._vocabulary: Optional[Dict[str, Any]] = None

        logger.info(f"ArtifactService initialized with ontology at {ontology_path}")

    def get_encoding(self, reference: str) -> Dict[str, Any]:
        """Load encoding files for a reference.

        Args:
            reference: Reference string like 'YD 87' or 'yd_87'

        Returns:
            Dict with encoding data:
            - reference: Parsed reference string
            - files: List of LP file contents
            - rules: Extracted rules with metadata
            - predicates_used: Set of predicates used
        """
        ref = ArtifactReference.parse(reference)
        corpus_dir = self._corpus_path / ref.corpus_path()

        if not corpus_dir.exists():
            return {
                "reference": str(ref),
                "exists": False,
                "files": [],
                "rules": [],
                "predicates_used": [],
            }

        files = []
        rules = []
        predicates_used = set()

        for lp_file in sorted(corpus_dir.glob("*.lp")):
            content = lp_file.read_text(encoding="utf-8")
            files.append({
                "name": lp_file.name,
                "content": content,
                "path": str(lp_file.relative_to(self._ontology_path.parent)),
            })

            # Extract rules and predicates
            extracted = self._extract_rules(content)
            rules.extend(extracted["rules"])
            predicates_used.update(extracted["predicates"])

        return {
            "reference": str(ref),
            "exists": True,
            "files": files,
            "rules": rules,
            "predicates_used": list(predicates_used),
        }

    def get_source_text(self, reference: str) -> Dict[str, Any]:
        """Get Hebrew source text for a reference.

        For now, returns placeholder structure. In production, would
        integrate with Sefaria API or local source database.

        Args:
            reference: Reference string

        Returns:
            Dict with source text data
        """
        ref = ArtifactReference.parse(reference)

        # Map section codes to Sefaria references
        section_map = {
            "yd": "Shulchan Arukh, Yoreh De'ah",
            "oh": "Shulchan Arukh, Orach Chayyim",
            "eh": "Shulchan Arukh, Even Ha'Ezer",
            "cm": "Shulchan Arukh, Choshen Mishpat",
        }

        sefaria_ref = f"{section_map.get(ref.section, ref.section)} {ref.siman}"
        if ref.seif:
            sefaria_ref += f":{ref.seif}"

        return {
            "reference": str(ref),
            "sefaria_reference": sefaria_ref,
            "sefaria_url": f"https://www.sefaria.org/{sefaria_ref.replace(' ', '_')}",
            "mechaber": {
                "hebrew": self._get_sample_hebrew(ref),
                "english": None,  # Would come from Sefaria
            },
            "rema": {
                "hebrew": None,  # Would come from Sefaria
                "english": None,
            },
            "commentaries": self._get_commentary_refs(ref),
        }

    def get_vocabulary(self) -> Dict[str, Any]:
        """Load vocabulary from base.yaml.

        Returns:
            Vocabulary dict with predicates, sorts, enumerations
        """
        if self._vocabulary is not None:
            return self._vocabulary

        vocab_path = self._dsl_path / "vocabulary" / "base.yaml"
        if not vocab_path.exists():
            logger.warning(f"Vocabulary file not found: {vocab_path}")
            return {"predicates": [], "sorts": [], "enumerations": {}}

        with open(vocab_path, "r", encoding="utf-8") as f:
            self._vocabulary = yaml.safe_load(f)

        return self._vocabulary

    def list_corpus_references(self) -> List[Dict[str, Any]]:
        """List all available corpus references.

        Returns:
            List of reference info dicts
        """
        references = []

        if not self._corpus_path.exists():
            return references

        for corpus_dir in sorted(self._corpus_path.iterdir()):
            if corpus_dir.is_dir() and not corpus_dir.name.startswith("_"):
                # Parse directory name (e.g., "yd_87")
                parts = corpus_dir.name.split("_")
                if len(parts) == 2:
                    section, siman = parts
                    try:
                        ref = ArtifactReference(section, int(siman))
                        lp_files = list(corpus_dir.glob("*.lp"))

                        references.append({
                            "reference": str(ref),
                            "directory": corpus_dir.name,
                            "file_count": len(lp_files),
                            "files": [f.name for f in lp_files],
                        })
                    except (ValueError, IndexError):
                        continue

        return references

    def _extract_rules(self, content: str) -> Dict[str, Any]:
        """Extract rules and predicates from LP content.

        Args:
            content: LP file content

        Returns:
            Dict with rules and predicates
        """
        rules = []
        predicates = set()

        # Simple rule extraction (head :- body or head.)
        lines = content.split("\n")
        current_rule = ""

        for line in lines:
            line = line.strip()

            # Skip comments and empty lines
            if not line or line.startswith("%"):
                # Check for makor/source comment
                if line.startswith("% SA ") or line.startswith("% Source:"):
                    continue
                continue

            # Skip directives
            if line.startswith("#"):
                continue

            current_rule += " " + line

            # Check if rule is complete (ends with .)
            if line.endswith("."):
                rule_text = current_rule.strip()

                # Extract predicate names
                pred_matches = re.findall(r"([a-z_][a-z0-9_]*)\s*\(", rule_text)
                predicates.update(pred_matches)

                # Parse rule structure
                if ":-" in rule_text:
                    head, body = rule_text.split(":-", 1)
                    rules.append({
                        "text": rule_text,
                        "head": head.strip(),
                        "body": body.strip().rstrip("."),
                        "type": "rule",
                    })
                else:
                    rules.append({
                        "text": rule_text,
                        "head": rule_text.rstrip("."),
                        "body": None,
                        "type": "fact",
                    })

                current_rule = ""

        return {"rules": rules, "predicates": predicates}

    def _get_sample_hebrew(self, ref: ArtifactReference) -> Optional[str]:
        """Get sample Hebrew text (placeholder for real integration)."""
        # Sample texts for YD 87 (Basar Bechalav)
        if ref.section == "yd" and ref.siman == 87:
            samples = {
                1: "בשר בהמה טהורה אסור לבשלו בחלב, ואסור לאכלו, ואסור בהנאה",
                2: "בשר חיה ועוף עם חלב אינו אסור מן התורה",
                3: "דגים שבשלן בחלב מותרין באכילה",
            }
            return samples.get(ref.seif)
        return None

    def _get_commentary_refs(self, ref: ArtifactReference) -> List[Dict[str, Any]]:
        """Get commentary references for a source."""
        commentaries = []

        # Check if interpretations exist
        interp_dir = self._ontology_path / "interpretations"
        if interp_dir.exists():
            for interp_file in interp_dir.glob("*.lp"):
                name = interp_file.stem
                commentaries.append({
                    "name": name.title(),
                    "code": name,
                    "has_encoding": True,
                })

        return commentaries
