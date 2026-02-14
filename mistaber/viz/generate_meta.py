"""Generate meta.lp from base.yaml -- single source of truth.

Emits domain-level meta-atoms and provenance atoms including:
- domain/2, enum_type/1, enum_value/2 (existing)
- predicate_def/4, predicate_arg/3 (existing)
- sort_info/3 -- sort descriptions
- predicate_hebrew/2 -- Hebrew labels for predicates
- predicate_mandatory/1, predicate_derived/1 -- flags
- predicate_source/2, sort_source/2 -- build provenance (HLL file origin)
- predicate_encoding_note/2, sort_encoding_note/2 -- encoding rationale
- world_era/2, world_endorsement_mode/2, world_aware_of/2 -- world metadata
- interpretation_source/3 -- interpretation provenance
"""

from pathlib import Path
from typing import Any, Dict, List, Union

import yaml

# Sorts with intrinsic ordering (for ordering_def generation)
ORDERED_SORTS = {"madrega_type", "stringency_level"}


def load_vocabulary(path: Union[Path, None] = None) -> Dict[str, Any]:
    """Load the canonical vocabulary from base.yaml."""
    if path is None:
        path = Path(__file__).parent.parent / "dsl" / "vocabulary" / "base.yaml"
    with open(path) as f:
        data: Dict[str, Any] = yaml.safe_load(f)
        return data


def _parse_sort(sort_entry: Union[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Parse sort entry into a normalized dict with name, domain, description."""
    if isinstance(sort_entry, str):
        return {"name": sort_entry, "domain": "normative", "description": ""}
    return {
        "name": sort_entry["name"],
        "domain": sort_entry.get("domain", "normative"),
        "description": sort_entry.get("description", ""),
        "source_file": sort_entry.get("source_file", ""),
        "encoding_note": sort_entry.get("encoding_note", ""),
    }


def _escape_asp_string(s: str) -> str:
    """Escape a string for use in ASP double-quoted atoms."""
    return s.replace("\\", "\\\\").replace('"', '\\"')


def generate_meta_lp(vocab: Dict[str, Any]) -> str:
    """Generate meta.lp content from vocabulary."""
    lines: List[str] = [
        "%% =============================================================================",
        "%% META-ONTOLOGY: Auto-generated from base.yaml -- DO NOT EDIT",
        "%% Regenerate with: python -m mistaber.viz.generate_meta",
        "%% =============================================================================",
        "",
    ]

    # Parse all sorts once
    parsed_sorts = [_parse_sort(s) for s in vocab.get("sorts", [])]

    # ── Domain classification ──────────────────────────────────────────────
    lines.append("%% Domain classification")
    lines.append("%% domain(SortName, DomainType)")
    for s in parsed_sorts:
        lines.append(f"domain({s['name']}, {s['domain']}).")
    lines.append("")

    # ── Sort descriptions (NEW) ────────────────────────────────────────────
    lines.append("%% Sort descriptions")
    lines.append("%% sort_info(SortName, DomainType, Description)")
    for s in parsed_sorts:
        desc = _escape_asp_string(s["description"])
        lines.append(f'sort_info({s["name"]}, {s["domain"]}, "{desc}").')
    lines.append("")

    # ── Sort provenance (NEW) ──────────────────────────────────────────────
    sort_sources = [
        (s["name"], s.get("source_file", "")) for s in parsed_sorts if s.get("source_file")
    ]
    if sort_sources:
        lines.append("%% Sort provenance -- which HLL file introduced each sort")
        lines.append("%% sort_source(SortName, SourceFile)")
        for name, src in sort_sources:
            lines.append(f'sort_source({name}, "{_escape_asp_string(src)}").')
        lines.append("")

    # ── Sort encoding notes (NEW) ──────────────────────────────────────────
    sort_notes = [
        (s["name"], s.get("encoding_note", "")) for s in parsed_sorts if s.get("encoding_note")
    ]
    if sort_notes:
        lines.append("%% Sort encoding notes -- queryable rationale")
        lines.append("%% sort_encoding_note(SortName, Note)")
        for name, note in sort_notes:
            lines.append(f'sort_encoding_note({name}, "{_escape_asp_string(note)}").')
        lines.append("")

    # ── Enumeration types ──────────────────────────────────────────────────
    lines.append("%% Enumeration types")
    lines.append("%% enum_type(TypeName)")
    for enum_name in vocab.get("enumerations", {}).keys():
        lines.append(f"enum_type({enum_name}).")
    lines.append("")

    # ── Enumeration values ─────────────────────────────────────────────────
    lines.append("%% Enumeration values")
    lines.append("%% enum_value(TypeName, Value)")
    for enum_name, values in vocab.get("enumerations", {}).items():
        for value in values:
            lines.append(f"enum_value({enum_name}, {value}).")
    lines.append("")

    # ── Predicate definitions ──────────────────────────────────────────────
    lines.append("%% Predicate definitions")
    lines.append("%% predicate_def(Name, Arity, CWA, Description)")
    for pred in vocab.get("predicates", []):
        name = pred["name"]
        arity = pred["arity"]
        cwa = "true" if pred.get("cwa", True) else "false"
        desc = _escape_asp_string(pred.get("english", ""))
        lines.append(f'predicate_def({name}, {arity}, {cwa}, "{desc}").')
    lines.append("")

    # ── Predicate argument types ───────────────────────────────────────────
    lines.append("%% Predicate argument types")
    lines.append("%% predicate_arg(PredicateName, ArgPosition, SortName)")
    for pred in vocab.get("predicates", []):
        name = pred["name"]
        signature = pred.get("signature", [])
        for i, sort in enumerate(signature, 1):
            lines.append(f"predicate_arg({name}, {i}, {sort}).")
    lines.append("")

    # ── Predicate Hebrew names (NEW) ───────────────────────────────────────
    lines.append("%% Predicate Hebrew names")
    lines.append("%% predicate_hebrew(Name, HebrewLabel)")
    for pred in vocab.get("predicates", []):
        hebrew = pred.get("hebrew", "")
        if hebrew:
            lines.append(f'predicate_hebrew({pred["name"]}, "{_escape_asp_string(hebrew)}").')
    lines.append("")

    # ── Predicate mandatory flags (NEW) ────────────────────────────────────
    mandatory_preds = [p["name"] for p in vocab.get("predicates", []) if p.get("mandatory")]
    if mandatory_preds:
        lines.append("%% Mandatory predicates -- must have values for completeness")
        lines.append("%% predicate_mandatory(Name)")
        for name in mandatory_preds:
            lines.append(f"predicate_mandatory({name}).")
        lines.append("")

    # ── Predicate derived flags (NEW) ──────────────────────────────────────
    derived_preds = [p["name"] for p in vocab.get("predicates", []) if p.get("derived")]
    if derived_preds:
        lines.append("%% Derived predicates -- computed by rules, not asserted")
        lines.append("%% predicate_derived(Name)")
        for name in derived_preds:
            lines.append(f"predicate_derived({name}).")
        lines.append("")

    # ── Predicate provenance (NEW) ─────────────────────────────────────────
    pred_sources = [
        (p["name"], p["source_file"]) for p in vocab.get("predicates", []) if p.get("source_file")
    ]
    if pred_sources:
        lines.append("%% Predicate provenance -- which HLL file introduced each predicate")
        lines.append("%% predicate_source(Name, SourceFile)")
        for name, src in pred_sources:
            lines.append(f'predicate_source({name}, "{_escape_asp_string(src)}").')
        lines.append("")

    # ── Predicate encoding notes (NEW) ─────────────────────────────────────
    pred_notes = [(p["name"], p["note"]) for p in vocab.get("predicates", []) if p.get("note")]
    if pred_notes:
        lines.append("%% Predicate encoding notes -- queryable rationale")
        lines.append("%% predicate_encoding_note(Name, Note)")
        for name, note in pred_notes:
            lines.append(f'predicate_encoding_note({name}, "{_escape_asp_string(note)}").')
        lines.append("")

    # ── Ordering definitions ───────────────────────────────────────────────
    lines.append("%% Ordering definitions")
    lines.append("%% ordering_def(SortName, OrderingLabel)")
    for s in parsed_sorts:
        if s["name"] in ORDERED_SORTS:
            lines.append(f'ordering_def({s["name"]}, "{s["name"]}_order").')
    lines.append("")

    # ── World metadata ───────────────────────────────────────────────
    worlds = vocab.get("worlds", [])
    if worlds:
        lines.append("%% World metadata")
        lines.append(
            "%% world_def(Name) -- unconditional: ensures every world appears in the graph"
        )
        lines.append(
            "%% world_parent(Child, Parent) -- Kripke accessibility (child inherits parent)"
        )
        for w in worlds:
            wname = w["name"]
            # Always emit world_def so the extractor creates a WorldNode
            lines.append(f"world_def({wname}).")
            # Emit parent relationships as accessibility edges
            for parent in w.get("parents", []):
                lines.append(f"world_parent({wname}, {parent}).")
            if w.get("era"):
                lines.append(f'world_era({wname}, "{_escape_asp_string(w["era"])}").')
            endorsement = w.get("endorsement", "default")
            if endorsement != "default":
                lines.append(f"world_endorsement_mode({wname}, {endorsement}).")
            for other in w.get("awareness", []):
                lines.append(f"world_aware_of({wname}, {other}).")
            if w.get("encoding_note"):
                lines.append(
                    f'world_encoding_note({wname}, "{_escape_asp_string(w["encoding_note"])}").'
                )
        lines.append("")

    # ── Interpretation metadata (NEW) ──────────────────────────────────────
    interps = vocab.get("interpretations", [])
    if interps:
        lines.append("%% Interpretation metadata")
        lines.append("%% interpretation_source(Commentator, RuleId, SourceFile)")
        for entry in interps:
            commentator = entry["commentator"]
            for rule in entry.get("rules", []):
                rule_id = rule["rule"]
                source = rule.get("source_file", "")
                if source:
                    lines.append(
                        f'interpretation_source({commentator}, {rule_id}, "{_escape_asp_string(source)}").'
                    )
        lines.append("")

    # ── Constraint definitions placeholder ─────────────────────────────────
    lines.append("%% Constraint definitions (manual -- see ontology/schema/)")
    lines.append("%% constraint_def/3 facts should be added to ontology/schema/constraints.lp")
    lines.append("")

    # ── Visualization hints ────────────────────────────────────────────────
    lines.append("%% Visualization hints")
    lines.append("%% viz_hint(ElementName, ElementType, Property, Value)")
    domain_colors = {
        "physical": "#aaccff",
        "normative": "#c4e0a5",
        "classification": "#ffc",
    }
    for s in parsed_sorts:
        color = domain_colors.get(s["domain"], "#eee")
        lines.append(f'viz_hint({s["name"]}, sort, color, "{color}").')

    return "\n".join(lines)


def write_meta_lp(output_path: Union[Path, None] = None) -> Path:
    """Generate and write meta.lp file."""
    if output_path is None:
        output_path = Path(__file__).parent.parent / "ontology" / "meta.lp"

    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)
    output_path.write_text(content)
    return output_path


if __name__ == "__main__":
    path = write_meta_lp()
    print(f"Generated: {path}")
