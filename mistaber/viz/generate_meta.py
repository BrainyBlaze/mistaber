"""Generate meta.lp from base.yaml — single source of truth."""

from pathlib import Path
from typing import Any

import yaml

# Sorts with intrinsic ordering (for ordering_def generation)
ORDERED_SORTS = {"madrega_type", "stringency_level"}


def load_vocabulary(path: Path | None = None) -> dict[str, Any]:
    """Load the canonical vocabulary from base.yaml."""
    if path is None:
        path = Path(__file__).parent.parent / "dsl" / "vocabulary" / "base.yaml"
    with open(path) as f:
        data: dict[str, Any] = yaml.safe_load(f)
        return data


def _parse_sort(sort_entry: str | dict[str, Any]) -> tuple[str, str]:
    """Parse sort entry, returning (name, domain)."""
    if isinstance(sort_entry, str):
        # Legacy format: just a string, default to normative
        return sort_entry, "normative"
    return sort_entry["name"], sort_entry.get("domain", "normative")


def generate_meta_lp(vocab: dict[str, Any]) -> str:
    """Generate meta.lp content from vocabulary."""
    lines = [
        "%% =============================================================================",
        "%% META-ONTOLOGY: Auto-generated from base.yaml — DO NOT EDIT",
        "%% Regenerate with: python -m mistaber.viz.generate_meta",
        "%% =============================================================================",
        "",
    ]

    # Domain classification for sorts
    lines.append("%% Domain classification")
    lines.append("%% domain(SortName, DomainType)")
    for sort_entry in vocab.get("sorts", []):
        sort_name, domain = _parse_sort(sort_entry)
        lines.append(f"domain({sort_name}, {domain}).")
    lines.append("")

    # Enumeration types
    lines.append("%% Enumeration types")
    lines.append("%% enum_type(TypeName)")
    for enum_name in vocab.get("enumerations", {}).keys():
        lines.append(f"enum_type({enum_name}).")
    lines.append("")

    # Enumeration values
    lines.append("%% Enumeration values")
    lines.append("%% enum_value(TypeName, Value)")
    for enum_name, values in vocab.get("enumerations", {}).items():
        for value in values:
            lines.append(f"enum_value({enum_name}, {value}).")
    lines.append("")

    # Predicate definitions
    lines.append("%% Predicate definitions")
    lines.append("%% predicate_def(Name, Arity, CWA, Description)")
    for pred in vocab.get("predicates", []):
        name = pred["name"]
        arity = pred["arity"]
        cwa = "true" if pred.get("cwa", True) else "false"
        desc = pred.get("english", "").replace('"', '\\"')
        lines.append(f'predicate_def({name}, {arity}, {cwa}, "{desc}").')
    lines.append("")

    # Predicate argument types
    lines.append("%% Predicate argument types")
    lines.append("%% predicate_arg(PredicateName, ArgPosition, SortName)")
    for pred in vocab.get("predicates", []):
        name = pred["name"]
        signature = pred.get("signature", [])
        for i, sort in enumerate(signature, 1):
            lines.append(f"predicate_arg({name}, {i}, {sort}).")
    lines.append("")

    # Ordering definitions
    lines.append("%% Ordering definitions")
    lines.append("%% ordering_def(SortName, OrderingLabel)")
    for sort_entry in vocab.get("sorts", []):
        sort_name, _ = _parse_sort(sort_entry)
        if sort_name in ORDERED_SORTS:
            lines.append(f'ordering_def({sort_name}, "{sort_name}_order").')
    lines.append("")

    # Constraint definitions placeholder
    lines.append("%% Constraint definitions (manual — see ontology/schema/)")
    lines.append("%% constraint_def/3 facts should be added to ontology/schema/constraints.lp")
    lines.append("")

    # Visualization hints
    lines.append("%% Visualization hints")
    lines.append("%% viz_hint(ElementName, ElementType, Property, Value)")
    domain_colors = {
        "physical": "#aaccff",
        "normative": "#c4e0a5",
        "classification": "#ffc",
    }
    for sort_entry in vocab.get("sorts", []):
        sort_name, domain = _parse_sort(sort_entry)
        color = domain_colors.get(domain, "#eee")
        lines.append(f'viz_hint({sort_name}, sort, color, "{color}").')

    return "\n".join(lines)


def write_meta_lp(output_path: Path | None = None) -> Path:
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
