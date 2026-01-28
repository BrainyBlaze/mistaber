"""Artifact service for loading corpus files and source texts.

This service provides access to:
- HLL/LP encoding files from the corpus
- Source text references (Hebrew) via Sefaria API
- Commentary references (Shach, Taz, etc.)
- Vocabulary definitions
"""

import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx
import yaml

logger = logging.getLogger(__name__)

# Sefaria API configuration
SEFARIA_API_BASE = "https://www.sefaria.org/api/v3"
SEFARIA_TEXTS_API = "https://www.sefaria.org/api/texts"

# HTTP client timeout
HTTP_TIMEOUT = 10.0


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

    def to_sefaria_ref(self) -> str:
        """Convert to Sefaria reference format.

        Returns:
            Sefaria reference string (e.g., "Shulchan_Arukh,_Yoreh_De'ah.87.3")
        """
        section_map = {
            "yd": "Shulchan_Arukh,_Yoreh_De'ah",
            "oh": "Shulchan_Arukh,_Orach_Chayyim",
            "eh": "Shulchan_Arukh,_Even_HaEzer",
            "cm": "Shulchan_Arukh,_Choshen_Mishpat",
        }
        base = section_map.get(self.section, self.section)
        ref = f"{base}.{self.siman}"
        if self.seif:
            ref += f".{self.seif}"
        return ref

    def to_display_sefaria_ref(self) -> str:
        """Convert to human-readable Sefaria reference.

        Returns:
            Display reference string (e.g., "Shulchan Arukh, Yoreh De'ah 87:3")
        """
        section_map = {
            "yd": "Shulchan Arukh, Yoreh De'ah",
            "oh": "Shulchan Arukh, Orach Chayyim",
            "eh": "Shulchan Arukh, Even HaEzer",
            "cm": "Shulchan Arukh, Choshen Mishpat",
        }
        base = section_map.get(self.section, self.section.upper())
        ref = f"{base} {self.siman}"
        if self.seif:
            ref += f":{self.seif}"
        return ref

    def __str__(self) -> str:
        if self.seif:
            return f"{self.section.upper()} {self.siman}:{self.seif}"
        return f"{self.section.upper()} {self.siman}"


class SefariaClient:
    """Client for Sefaria API text retrieval."""

    def __init__(self) -> None:
        """Initialize Sefaria client."""
        self._client: Optional[httpx.Client] = None

    def _get_client(self) -> httpx.Client:
        """Get or create HTTP client."""
        if self._client is None:
            self._client = httpx.Client(timeout=HTTP_TIMEOUT)
        return self._client

    def get_text(
        self, reference: str, with_commentary: bool = False
    ) -> Dict[str, Any]:
        """Fetch text from Sefaria API.

        Args:
            reference: Sefaria reference (e.g., "Shulchan_Arukh,_Yoreh_De'ah.87.3")
            with_commentary: Whether to include commentary

        Returns:
            Dict with hebrew, english text and metadata
        """
        client = self._get_client()

        # URL encode the reference
        url = f"{SEFARIA_TEXTS_API}/{reference}"
        params = {"context": "0", "pad": "0"}
        if with_commentary:
            params["commentary"] = "1"

        try:
            response = client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            result: Dict[str, Any] = {
                "reference": reference,
                "hebrew": None,
                "english": None,
                "he_title": data.get("heTitle"),
                "en_title": data.get("title"),
            }

            # Extract Hebrew text (strip Sefaria HTML tags)
            he_text = data.get("he")
            if isinstance(he_text, list):
                result["hebrew"] = self._flatten_text(he_text)
            elif isinstance(he_text, str):
                result["hebrew"] = self._strip_html(he_text)

            # Extract English text (strip Sefaria HTML tags)
            en_text = data.get("text")
            if isinstance(en_text, list):
                result["english"] = self._flatten_text(en_text)
            elif isinstance(en_text, str):
                result["english"] = self._strip_html(en_text)

            return result

        except httpx.HTTPStatusError as e:
            logger.warning(f"Sefaria API error for {reference}: {e.response.status_code}")
            return {"reference": reference, "error": str(e), "hebrew": None, "english": None}
        except httpx.RequestError as e:
            logger.warning(f"Sefaria request error for {reference}: {e}")
            return {"reference": reference, "error": str(e), "hebrew": None, "english": None}
        except Exception as e:
            logger.exception(f"Unexpected error fetching {reference}: {e}")
            return {"reference": reference, "error": str(e), "hebrew": None, "english": None}

    def _flatten_text(self, text: Any, separator: str = " ") -> str:
        """Recursively flatten nested text arrays to single string.

        Sefaria returns nested arrays for segmented texts.
        HTML tags (e.g. ``<i data-commentator="...">``, ``<small>``,
        ``<b>``, ``<br>``) are stripped so the frontend receives
        clean plain text.
        """
        if isinstance(text, str):
            return self._strip_html(text)
        if isinstance(text, list):
            parts = [self._flatten_text(item, separator) for item in text if item]
            return separator.join(parts)
        return str(text) if text else ""

    @staticmethod
    def _strip_html(text: str) -> str:
        """Remove HTML tags from Sefaria text content.

        Handles common Sefaria markup: ``<i data-commentator>`` position
        markers, ``<small>`` Rema gloss wrappers, ``<b>`` emphasis,
        and ``<br>`` line breaks (replaced with spaces).
        """
        # Replace <br> variants with space before stripping
        cleaned = re.sub(r"<br\s*/?>", " ", text)
        # Strip all remaining HTML tags
        cleaned = re.sub(r"<[^>]+>", "", cleaned)
        # Collapse multiple spaces
        cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
        return cleaned

    def close(self) -> None:
        """Close HTTP client."""
        if self._client:
            self._client.close()
            self._client = None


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
        self._sefaria_client = SefariaClient()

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
        """Get Hebrew source text for a reference via Sefaria API.

        Args:
            reference: Reference string

        Returns:
            Dict with source text data including Hebrew text from Sefaria
        """
        ref = ArtifactReference.parse(reference)

        # Build Sefaria reference
        sefaria_ref = ref.to_sefaria_ref()
        display_ref = ref.to_display_sefaria_ref()
        sefaria_url = f"https://www.sefaria.org/{sefaria_ref.replace(',', '%2C')}"

        # Fetch from Sefaria API
        sefaria_data = self._sefaria_client.get_text(sefaria_ref)

        # Try to get Rema text if it's a seif with Rema gloss
        rema_data = None
        if ref.seif:
            rema_ref = f"Rema_on_{ref.to_sefaria_ref()}"
            rema_data = self._sefaria_client.get_text(rema_ref)
            # Only keep if we got actual text
            if rema_data.get("error") or not rema_data.get("hebrew"):
                rema_data = None

        return {
            "reference": str(ref),
            "sefaria_reference": display_ref,
            "sefaria_url": sefaria_url,
            "mechaber": {
                "hebrew": sefaria_data.get("hebrew"),
                "english": sefaria_data.get("english"),
            },
            "rema": {
                "hebrew": rema_data.get("hebrew") if rema_data else None,
                "english": rema_data.get("english") if rema_data else None,
            } if rema_data else None,
            "commentaries": self._get_commentary_refs(ref),
            "metadata": {
                "he_title": sefaria_data.get("he_title"),
                "en_title": sefaria_data.get("en_title"),
                "api_error": sefaria_data.get("error"),
            },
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

    def _get_commentary_refs(self, ref: ArtifactReference) -> List[Dict[str, Any]]:
        """Get commentary references for a source.

        Returns list of available commentaries with Sefaria references.
        """
        commentaries = []

        # Standard Shulchan Aruch commentaries with their Sefaria names
        commentary_map = {
            "shach": {"name": "Shach", "sefaria": "Shakh_on_Shulchan_Arukh,_Yoreh_De'ah"},
            "taz": {"name": "Taz", "sefaria": "Turei_Zahav_on_Shulchan_Arukh,_Yoreh_De'ah"},
            "rema": {"name": "Rema", "sefaria": "Rema_on_Shulchan_Arukh,_Yoreh_De'ah"},
            "gra": {"name": "Gra", "sefaria": "Beur_HaGra_on_Shulchan_Arukh,_Yoreh_De'ah"},
        }

        # Check if interpretations exist in corpus
        interp_dir = self._ontology_path / "interpretations"
        encoded_interps = set()
        if interp_dir.exists():
            for interp_file in interp_dir.glob("*.lp"):
                encoded_interps.add(interp_file.stem.lower())

        # Add commentaries
        for code, info in commentary_map.items():
            if ref.section == "yd":  # Only for Yoreh De'ah
                sefaria_ref = f"{info['sefaria']}.{ref.siman}"
                if ref.seif:
                    sefaria_ref += f".{ref.seif}"

                commentaries.append({
                    "name": info["name"],
                    "code": code,
                    "has_encoding": code in encoded_interps,
                    "sefaria_ref": sefaria_ref,
                    "sefaria_url": f"https://www.sefaria.org/{sefaria_ref.replace(',', '%2C')}",
                })

        return commentaries

    def __del__(self):
        """Cleanup HTTP client on destruction."""
        self._sefaria_client.close()
