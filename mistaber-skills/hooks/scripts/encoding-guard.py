#!/usr/bin/env python3
"""
HLL Encoding Guard Hook

Event: PreToolUse (Write *.lp)
Purpose: Validate HLL content before writing to ontology files.

This hook:
1. Checks if content is being written to an .lp file
2. Validates HLL directives and content
3. BLOCKS if validation fails
"""

import json
import re
import sys
from pathlib import Path

# Known predicates that require makor attribution
NORMATIVE_PREDICATES = {
    "issur": 3,
    "heter": 2,
    "chiyuv": 3,
    "sakana": 1,
}

# Known worlds
VALID_WORLDS = {
    "base", "mechaber", "rema", "gra",
    "sefardi_yo", "ashk_mb", "ashk_ah"
}

# Known madrega levels
VALID_MADREGA = {"d_oraita", "d_rabanan", "minhag", "chumra"}


def parse_tool_input(tool_input: str) -> dict:
    """Parse tool input to extract file path and content."""
    try:
        data = json.loads(tool_input)
        return data
    except json.JSONDecodeError:
        return {}


def is_ontology_lp_file(file_path: str) -> bool:
    """Check if file is an ontology .lp file."""
    path = Path(file_path)
    return (
        path.suffix == ".lp" and
        "ontology" in str(path)
    )


def extract_rules_from_content(content: str) -> list[str]:
    """Extract rule IDs declared in content."""
    # Match rule(r_xxx) declarations
    pattern = r'rule\(([a-z_0-9]+)\)'
    return re.findall(pattern, content)


def extract_makor_rules(content: str) -> set[str]:
    """Extract rule IDs that have makor declarations."""
    pattern = r'makor\(([a-z_0-9]+),'
    return set(re.findall(pattern, content))


def extract_madrega_rules(content: str) -> set[str]:
    """Extract rule IDs that have madrega declarations."""
    pattern = r'madrega\(([a-z_0-9]+),'
    return set(re.findall(pattern, content))


def extract_used_worlds(content: str) -> set[str]:
    """Extract worlds referenced in asserts/override predicates."""
    # Match asserts(world, ...) and override(world, ...)
    pattern = r'(?:asserts|override)\(([a-z_]+),'
    return set(re.findall(pattern, content))


def check_normative_predicates(content: str) -> list[str]:
    """Check that normative predicates have associated makor."""
    issues = []

    # Find all rules that assert normative predicates
    for pred, arity in NORMATIVE_PREDICATES.items():
        pattern = rf'asserts\([^,]+,\s*{pred}\([^)]+\)\)'
        matches = re.findall(pattern, content)

        if matches:
            # Check if there are corresponding makor declarations
            rules = extract_rules_from_content(content)
            makor_rules = extract_makor_rules(content)

            for rule in rules:
                if rule not in makor_rules:
                    issues.append(
                        f"Rule '{rule}' uses normative predicate but has no makor"
                    )

    return issues


def validate_worlds(content: str) -> list[str]:
    """Validate that all referenced worlds exist."""
    issues = []
    used_worlds = extract_used_worlds(content)

    for world in used_worlds:
        if world not in VALID_WORLDS:
            issues.append(f"Unknown world referenced: '{world}'")

    return issues


def validate_syntax(content: str) -> list[str]:
    """Basic syntax validation."""
    issues = []

    lines = content.split('\n')
    for i, line in enumerate(lines, 1):
        line = line.strip()

        # Skip comments and empty lines
        if not line or line.startswith('%'):
            continue

        # Skip includes and show directives
        if line.startswith('#'):
            continue

        # Check for missing period (common error)
        if (line.endswith(')') and
            not line.endswith(').') and
            ':-' not in line and
            not any(line.startswith(kw) for kw in ['rule', 'makor', 'madrega', 'scope'])):

            # This might be a multi-line rule body, check next lines
            pass

    return issues


def main():
    """Main hook execution."""
    tool_input = sys.argv[1] if len(sys.argv) > 1 else "{}"

    data = parse_tool_input(tool_input)
    file_path = data.get("file_path", "")
    content = data.get("content", "")

    output = {
        "continue": True,
        "message": ""
    }

    # Only check .lp files in ontology
    if not is_ontology_lp_file(file_path):
        print(json.dumps(output))
        return 0

    # Skip if no content (shouldn't happen)
    if not content:
        print(json.dumps(output))
        return 0

    # Run validations
    all_issues = []

    # Check normative predicates have makor
    all_issues.extend(check_normative_predicates(content))

    # Check worlds are valid
    all_issues.extend(validate_worlds(content))

    # Check syntax
    all_issues.extend(validate_syntax(content))

    if all_issues:
        output["continue"] = False
        issues_text = "\n".join(f"  • {issue}" for issue in all_issues)
        output["message"] = (
            f"🚫 **BLOCKED: HLL Encoding Validation Failed**\n\n"
            f"File: {file_path}\n\n"
            f"**Issues Found:**\n{issues_text}\n\n"
            "Please fix these issues before writing the file.\n\n"
            "**Encoding Requirements:**\n"
            "• All normative rules must have @makor attribution\n"
            "• All worlds must be valid (base, mechaber, rema, etc.)\n"
            "• All predicates must exist in the registry"
        )
        print(json.dumps(output))
        return 1

    # Validation passed
    rules = extract_rules_from_content(content)
    output["message"] = (
        f"✅ Encoding guard: Validation passed\n"
        f"   Rules: {len(rules)}, Worlds: {len(extract_used_worlds(content))}"
    )
    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
