#!/usr/bin/env python3
"""
Generate Mermaid derivation chain diagram from corpus YAML.

This script reads a corpus YAML file and generates a Mermaid diagram
showing the derivation chain from SA to Torah/Mishnah sources.

Usage:
    python generate-mermaid.py corpus-sources-YD-88-1.yaml
    python generate-mermaid.py corpus-sources-YD-88-1.yaml -o chain.mermaid
"""

import argparse
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    print("Error: PyYAML required. Install with: pip install pyyaml", file=sys.stderr)
    sys.exit(1)


def sanitize_id(text: str) -> str:
    """Create a valid Mermaid node ID from text."""
    # Replace problematic characters
    sanitized = text.replace(" ", "_")
    sanitized = sanitized.replace(",", "")
    sanitized = sanitized.replace(":", "_")
    sanitized = sanitized.replace("'", "")
    sanitized = sanitized.replace('"', "")
    sanitized = sanitized.replace(".", "_")
    sanitized = sanitized.replace("-", "_")
    sanitized = sanitized.replace("(", "")
    sanitized = sanitized.replace(")", "")

    # Ensure starts with letter
    if sanitized and not sanitized[0].isalpha():
        sanitized = "n_" + sanitized

    return sanitized[:30]  # Limit length


def get_node_style(entry: dict[str, Any]) -> str:
    """Determine node style based on source type."""
    source = entry.get("source", "").lower()
    terminus_type = entry.get("type", "")

    if terminus_type == "torah" or "shemot" in source or "devarim" in source:
        return ":::torah"
    elif terminus_type == "mishnah" or "mishnah" in source.lower():
        return ":::mishnah"
    elif "gemara" in source.lower() or "chullin" in source.lower():
        return ":::gemara"
    elif "rambam" in source.lower():
        return ":::rishon"
    elif "tur" in source.lower():
        return ":::rishon"
    elif "sa" in source.lower() or "shulchan" in source.lower():
        return ":::sa"
    elif "shach" in source.lower() or "taz" in source.lower():
        return ":::acharon"
    else:
        return ""


def format_label(entry: dict[str, Any]) -> str:
    """Format node label for display."""
    source = entry.get("source", "Unknown")
    # Escape quotes in label
    source = source.replace('"', "'")
    return source


def generate_mermaid(corpus: dict[str, Any]) -> str:
    """Generate Mermaid diagram from corpus derivation chain."""
    chain = corpus.get("derivation_chain", [])
    if not chain:
        return "graph TD\n    EMPTY[\"No derivation chain found\"]"

    # Group by branch
    branches: dict[str, list[dict[str, Any]]] = {}
    for entry in chain:
        branch = entry.get("branch", "main")
        if branch not in branches:
            branches[branch] = []
        branches[branch].append(entry)

    # Build mermaid output
    lines = [
        "graph TD",
        "    %% Derivation Chain Diagram",
        f"    %% Reference: {corpus.get('reference', 'Unknown')}",
        "",
        "    %% Style definitions",
        "    classDef torah fill:#FFD700,stroke:#B8860B,color:#000",
        "    classDef mishnah fill:#98FB98,stroke:#228B22,color:#000",
        "    classDef gemara fill:#87CEEB,stroke:#4682B4,color:#000",
        "    classDef rishon fill:#DDA0DD,stroke:#8B008B,color:#000",
        "    classDef sa fill:#FFA07A,stroke:#FF4500,color:#000",
        "    classDef acharon fill:#F0E68C,stroke:#BDB76B,color:#000",
        "",
    ]

    # Process each branch
    node_ids: dict[str, str] = {}  # Map source to node ID
    edges: list[str] = []

    for branch_name, entries in branches.items():
        if len(branches) > 1:
            lines.append(f"    %% Branch: {branch_name}")

        # Sort by level
        sorted_entries = sorted(entries, key=lambda x: x.get("level", 0))

        prev_id = None
        for entry in sorted_entries:
            source = entry.get("source", "Unknown")
            node_id = sanitize_id(source)

            # Handle duplicates
            if node_id in node_ids.values():
                # Find existing node with same source
                for src, nid in node_ids.items():
                    if nid == node_id and src != source:
                        node_id = node_id + "_" + branch_name[:5]
                        break

            node_ids[source] = node_id

            # Create node
            label = format_label(entry)
            style = get_node_style(entry)
            if style:
                lines.append(f'    {node_id}["{label}"]{style}')
            else:
                lines.append(f'    {node_id}["{label}"]')

            # Create edge from previous
            if prev_id:
                edges.append(f"    {prev_id} --> {node_id}")

            prev_id = node_id

    # Add edges
    if edges:
        lines.append("")
        lines.append("    %% Connections")
        lines.extend(edges)

    # Handle machloket branches with connections
    machloket = corpus.get("machloket", [])
    if machloket and len(branches) > 1:
        lines.append("")
        lines.append("    %% Machloket connections")
        # Connect common sources if they exist
        for m in machloket:
            lines.append(f"    %% Dispute: {m.get('topic', 'unknown')}")

    # Add legend if multiple types
    lines.extend(
        [
            "",
            "    %% Legend",
            "    subgraph Legend",
            '        L_TORAH[("Torah")]:::torah',
            '        L_MISH[("Mishnah")]:::mishnah',
            '        L_GEM[("Gemara")]:::gemara',
            '        L_RISHON[("Rishon")]:::rishon',
            '        L_SA[("SA")]:::sa',
            "    end",
        ]
    )

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate Mermaid derivation chain diagram from corpus YAML"
    )
    parser.add_argument("file", help="Path to corpus YAML file")
    parser.add_argument(
        "-o",
        "--output",
        help="Output file path (default: stdout)",
    )

    args = parser.parse_args()

    file_path = Path(args.file)
    if not file_path.exists():
        print(f"Error: File not found: {file_path}", file=sys.stderr)
        return 1

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            corpus = yaml.safe_load(f)
    except yaml.YAMLError as e:
        print(f"Error: Invalid YAML: {e}", file=sys.stderr)
        return 1

    if not isinstance(corpus, dict):
        print("Error: Corpus must be a YAML mapping", file=sys.stderr)
        return 1

    mermaid = generate_mermaid(corpus)

    if args.output:
        output_path = Path(args.output)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(mermaid)
        print(f"Mermaid diagram written to: {output_path}")
    else:
        print(mermaid)

    return 0


if __name__ == "__main__":
    sys.exit(main())
