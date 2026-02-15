"""YAML merger — merges BuildManifest into base.yaml with conflict detection.

Takes a BuildManifest (aggregated @declare/@sort/@enum/@world_def directives)
and merges new entries into the canonical base.yaml registry. Validates the
result via PredicateRegistry.load() to ensure consistency.
"""

import tempfile
from pathlib import Path
from typing import Any, Dict, List, Set

import yaml

from mistaber.dsl.build_manifest import BuildManifest
from mistaber.dsl.vocabulary.registry import PredicateRegistry


class MergeError(Exception):
    """Raised when merging fails due to conflicts."""

    pass


class YAMLMerger:
    """Merges BuildManifest declarations into base.yaml."""

    def __init__(self, base_yaml_path: Path):
        """Initialize with path to base.yaml.

        Args:
            base_yaml_path: Path to the base.yaml file
        """
        self.base_yaml_path = base_yaml_path
        self._data = self._load()

    def _load(self) -> Dict[str, Any]:
        with open(self.base_yaml_path, "r", encoding="utf-8") as f:
            result: Dict[str, Any] = yaml.safe_load(f)
            return result

    def _get_existing_sort_names(self) -> Set[str]:
        """Get set of sort names already in base.yaml."""
        names = set()
        for entry in self._data.get("sorts", []):
            if isinstance(entry, str):
                names.add(entry)
            else:
                names.add(entry["name"])
        return names

    def _get_existing_pred_names(self) -> Dict[str, int]:
        """Get dict of predicate name → arity already in base.yaml."""
        result = {}
        for pred in self._data.get("predicates", []):
            result[pred["name"]] = pred["arity"]
        return result

    def merge(self, manifest: BuildManifest) -> Dict[str, Any]:
        """Merge manifest into base.yaml data, returning updated data.

        Args:
            manifest: BuildManifest with collected directives

        Returns:
            Updated YAML data dict

        Raises:
            MergeError: On conflicts (arity mismatch, undefined sort, etc.)
        """
        # Deep-ish copy to avoid mutating self._data
        sorts: List[Any] = list(self._data.get("sorts", []))
        predicates: List[Any] = list(self._data.get("predicates", []))
        enumerations: Dict[str, List[str]] = {
            k: list(v) for k, v in self._data.get("enumerations", {}).items()
        }
        metadata: Dict[str, Any] = dict(self._data.get("metadata", {}))
        data: Dict[str, Any] = {
            "sorts": sorts,
            "predicates": predicates,
            "enumerations": enumerations,
            "metadata": metadata,
        }

        existing_sort_names = self._get_existing_sort_names()
        existing_pred_map = self._get_existing_pred_names()

        # ── Merge sorts ──────────────────────────────────────────────
        for sort_name, sort_entry in manifest.sorts.items():
            if sort_name not in existing_sort_names:
                sorts.append(
                    {
                        "name": sort_entry.name,
                        "domain": sort_entry.domain,
                        "description": sort_entry.description,
                    }
                )
                existing_sort_names.add(sort_name)

        # ── Merge predicates ─────────────────────────────────────────
        # Collect all known sorts (existing + newly added from manifest)
        all_sort_names = existing_sort_names | set(manifest.sorts.keys())

        for pred_name, pred_entry in manifest.predicates.items():
            if pred_name in existing_pred_map:
                if existing_pred_map[pred_name] != pred_entry.arity:
                    raise MergeError(
                        f"Predicate '{pred_name}' arity {pred_entry.arity} "
                        f"conflicts with existing arity {existing_pred_map[pred_name]}"
                    )
                continue  # idempotent

            # Validate sorts in signature
            for sort_name in pred_entry.signature:
                if sort_name not in all_sort_names:
                    raise MergeError(
                        f"Predicate '{pred_name}' references undefined sort "
                        f"'{sort_name}' in signature {pred_entry.signature}"
                    )

            pred_dict: Dict[str, Any] = {
                "name": pred_entry.name,
                "arity": pred_entry.arity,
                "signature": pred_entry.signature,
                "hebrew": pred_entry.hebrew,
                "english": pred_entry.english,
                "cwa": pred_entry.cwa,
            }
            if pred_entry.mandatory:
                pred_dict["mandatory"] = True
            if pred_entry.derived:
                pred_dict["derived"] = True
            if pred_entry.note:
                pred_dict["note"] = pred_entry.note
            if pred_entry.safe_negation:
                pred_dict["safe_negation"] = True
            predicates.append(pred_dict)
            existing_pred_map[pred_name] = pred_entry.arity

        # ── Merge enumerations ───────────────────────────────────────
        for enum_name, enum_entry in manifest.enums.items():
            if enum_name in enumerations:
                existing_values = set(enumerations[enum_name])
                for val in enum_entry.values:
                    if val not in existing_values:
                        enumerations[enum_name].append(val)
            else:
                enumerations[enum_name] = list(enum_entry.values)

        # ── Merge worlds (new section) ───────────────────────────────
        worlds = list(data.get("worlds", []))
        existing_world_names = {w["name"] for w in worlds}
        for world_name, world_entry in manifest.worlds.items():
            if world_name not in existing_world_names:
                world_dict: Dict[str, Any] = {
                    "name": world_entry.name,
                    "parents": world_entry.parents,
                }
                if world_entry.era:
                    world_dict["era"] = world_entry.era
                if world_entry.endorsement != "default":
                    world_dict["endorsement"] = world_entry.endorsement
                if world_entry.awareness:
                    world_dict["awareness"] = world_entry.awareness
                if world_entry.encoding_note:
                    world_dict["encoding_note"] = world_entry.encoding_note
                worlds.append(world_dict)
                existing_world_names.add(world_name)
        data["worlds"] = worlds

        # ── Merge interpretations (new section) ──────────────────────
        interps = list(data.get("interpretations", []))
        existing_interp_pairs = {(i["commentator"], i["interprets"]) for i in interps}

        for interp in manifest.interprets:
            key = (interp.commentator, interp.target)
            if key not in existing_interp_pairs:
                interps.append(
                    {
                        "commentator": interp.commentator,
                        "interprets": interp.target,
                        "rules": [],
                    }
                )
                existing_interp_pairs.add(key)

        # Add interpretation rules to their commentator entries
        for interp_rule in manifest.interpretations:
            for entry in interps:
                if entry["commentator"] == interp_rule.commentator:
                    existing_rules = {r["rule"] for r in entry.get("rules", [])}
                    if interp_rule.rule_id not in existing_rules:
                        entry.setdefault("rules", []).append(
                            {
                                "rule": interp_rule.rule_id,
                                "type": interp_rule.action,
                                "condition": interp_rule.condition,
                                "source_file": interp_rule.source_file,
                            }
                        )
                    break

        data["interpretations"] = interps

        return data

    def merge_and_write(self, manifest: BuildManifest) -> Path:
        """Merge manifest and write updated base.yaml atomically.

        Writes to a temp file first, validates, then renames to avoid
        leaving a corrupted base.yaml if validation fails.

        Args:
            manifest: BuildManifest with collected directives

        Returns:
            Path to the updated base.yaml

        Raises:
            MergeError: On merge conflicts
            ValueError: If resulting YAML fails registry validation
        """
        data = self.merge(manifest)

        # Write to temp file in same directory (ensures same filesystem for rename)
        temp_path = self.base_yaml_path.with_suffix(".yaml.tmp")
        with open(temp_path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

        # Validate before replacing the original
        try:
            PredicateRegistry.load(temp_path)
        except Exception:
            temp_path.unlink(missing_ok=True)
            raise

        # Atomic rename
        temp_path.rename(self.base_yaml_path)

        return self.base_yaml_path

    def merge_and_validate(self, manifest: BuildManifest) -> Dict[str, Any]:
        """Merge and validate without writing to the original file.

        Useful for testing — writes to a temp file, validates, cleans up.

        Args:
            manifest: BuildManifest with collected directives

        Returns:
            Updated YAML data dict

        Raises:
            MergeError: On merge conflicts
            ValueError: If resulting YAML fails registry validation
        """
        data = self.merge(manifest)

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".yaml", delete=False, encoding="utf-8"
        ) as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
            temp_path = Path(f.name)

        try:
            PredicateRegistry.load(temp_path)
        finally:
            temp_path.unlink()

        return data
