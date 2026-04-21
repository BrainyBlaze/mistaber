#!/usr/bin/env python3
"""
HLL Encoding Guard Hook

Event: PreToolUse (Write)
Purpose: Enforce directive completeness in .hll files written to dsl/.

Enforces:
1. @declare for every new predicate head not in base.yaml registry
2. @encoding_note required in corpus files
3. @madrega required alongside @makor for normative rule blocks
4. @rule blocks required for normative assertions (asserts/override with makor)
5. @world_def required in world files

BLOCKS write if any enforcement check fails.
"""

import json
import os
import re
import sys
from pathlib import Path

# System predicates that never need @declare
SYSTEM_PREDICATES = frozenset(
    {
        "rule",
        "makor",
        "madrega",
        "scope",
        "world",
        "accessible",
        "asserts",
        "holds",
        "override",
        "machloket",
        "interpretation",
        "interprets",
        "endorses",
        "holds_via",
        "encoding_note",
        "adds_condition",
        "removes_condition",
        "expands_scope",
        "narrows_scope",
        "subsort",
        # Common infrastructure predicates used across all files
        "contains",
        "food",
        "mixture",
        "vessel",
    }
)

# Normative predicates whose presence triggers rule metadata requirements
NORMATIVE_HEADS = frozenset(
    {
        "issur",
        "heter",
        "chiyuv",
        "sakana",
        "no_sakana",
        "forbidden",
        "permitted",
        "safek",
    }
)

# Subset of normative predicates that require @madrega (they have a level parameter)
MADREGA_REQUIRED_HEADS = frozenset(
    {
        "issur",
        "chiyuv",
        "forbidden",
    }
)

# Valid worlds
VALID_WORLDS = frozenset(
    {
        "base",
        "mechaber",
        "rema",
        "gra",
        "sefardi_yo",
        "ashk_mb",
        "ashk_ah",
    }
)

# Valid madrega levels
VALID_MADREGA = frozenset({"d_oraita", "d_rabanan", "minhag", "chumra"})

# Locate base.yaml relative to this script
_SCRIPT_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _SCRIPT_DIR.parents[2]  # hooks/scripts/ → marketplace/plugins/mistaber-skills


def _base_yaml_candidates() -> list[Path]:
    """Build candidate paths for base.yaml.

    Resolution order (first match wins):
      1. Explicit override via MISTABER_BASE_YAML env var.
      2. Current worktree (WORKTREE_PATH/mistaber/dsl/vocabulary/base.yaml).
      3. Monorepo layout (the repo this plugin lives in as a subdirectory).
      4. Current working directory (standalone dev).
    For third-party users who install the plugin alone without the main
    mistaber repo, no candidate resolves — the guard then logs and passes
    (no hard-block), rather than pretending every predicate is undeclared.
    """
    candidates = []
    override = os.environ.get("MISTABER_BASE_YAML")
    if override:
        candidates.append(Path(override))
    wt = os.environ.get("WORKTREE_PATH")
    if wt:
        candidates.append(Path(wt) / "mistaber" / "dsl" / "vocabulary" / "base.yaml")
    candidates.append(_PROJECT_ROOT.parents[2] / "mistaber" / "dsl" / "vocabulary" / "base.yaml")
    candidates.append(Path("mistaber/dsl/vocabulary/base.yaml"))
    return candidates


def load_registry_predicates() -> set[str]:
    """Load registered predicate and sort names from base.yaml.

    Returns both predicate names and sort names, since sort names
    are used as predicates for sort membership (e.g., food(X)., mixture(M).).
    """
    for candidate in _base_yaml_candidates():
        if candidate.exists():
            content = candidate.read_text()
            names = set()
            # Extract names from all top-level list sections (sorts, predicates, enums)
            # Each entry starts with "- name: <value>" at column 0
            current_section = None
            for line in content.split("\n"):
                # Detect top-level section headers (must be at column 0, no indentation)
                # Using raw `line` not `stripped` to avoid matching sub-fields
                # like "  signature:" inside predicate entries
                if re.match(r"^[a-z_]+:\s*$", line):
                    current_section = line.strip().rstrip(":")
                    continue
                # Extract names from list entries
                if current_section in ("sorts", "predicates"):
                    m = re.match(r"^- name: (.+)$", line)
                    if m:
                        names.add(m.group(1).strip())
                # Also extract enum sort names and member names
                if current_section == "enums":
                    m = re.match(r"^- sort: (.+)$", line)
                    if m:
                        names.add(m.group(1).strip())
                    # Enum members (e.g., "  - basar") are constants, not predicates
            return names
    return set()


def strip_comments(content: str) -> str:
    """Remove % comments from content (preserving strings)."""
    lines = []
    for line in content.split("\n"):
        # Naive: strip everything after first % not inside quotes
        in_str = False
        result = []
        for ch in line:
            if ch == '"':
                in_str = not in_str
            if ch == "%" and not in_str:
                break
            result.append(ch)
        lines.append("".join(result))
    return "\n".join(lines)


def is_hll_in_dsl(file_path: str) -> bool:
    """Check if file is an .hll file in the dsl/ directory."""
    p = Path(file_path)
    return p.suffix == ".hll" and "dsl/" in str(p)


def is_corpus_file(file_path: str) -> bool:
    """Check if file is in dsl/corpus/."""
    return "dsl/corpus/" in file_path


def is_world_file(file_path: str) -> bool:
    """Check if file is in dsl/worlds/."""
    return "dsl/worlds/" in file_path


def extract_predicate_heads(code: str) -> set[str]:
    """Extract predicate names used as rule/fact heads (defined predicates).

    A head is the predicate at the start of a line, either as a fact (pred(...).)
    or rule head (pred(...) :- ...).
    """
    heads = set()
    for line in code.split("\n"):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        # Skip directives
        if stripped.startswith("@"):
            continue
        # Match predicate head: lowercase identifier followed by (
        m = re.match(r"([a-z_][a-z0-9_]*)\s*\(", stripped)
        if m:
            heads.add(m.group(1))
        # Also match headless constraints — no head predicate
    return heads


def extract_declared_predicates(content: str) -> set[str]:
    """Extract predicates declared via @declare directives."""
    return set(re.findall(r"@declare\(\s*([a-z_][a-z0-9_]*)\s*,", content))


def extract_rule_directives(content: str) -> list[str]:
    """Extract @rule IDs from directives."""
    return re.findall(r"@rule\(\s*([a-z_][a-z0-9_]*)\s*\)", content)


def extract_raw_rule_facts(code: str) -> set[str]:
    """Extract rule IDs from raw ASP rule() facts."""
    return set(re.findall(r"(?:^|\n)\s*rule\(\s*([a-z_][a-z0-9_]*)\s*\)\.", code))


def extract_raw_makor_rules(code: str) -> set[str]:
    """Extract rule IDs that have makor() facts."""
    return set(re.findall(r"makor\(\s*([a-z_][a-z0-9_]*)\s*,", code))


def extract_raw_madrega_rules(code: str) -> set[str]:
    """Extract rule IDs that have madrega() facts."""
    return set(re.findall(r"madrega\(\s*([a-z_][a-z0-9_]*)\s*,", code))


def extract_raw_scope_rules(code: str) -> set[str]:
    """Extract rule IDs that have scope() facts."""
    return set(re.findall(r"scope\(\s*([a-z_][a-z0-9_]*)\s*,", code))


def has_normative_assertion(code: str) -> bool:
    """Check if file contains normative assertions (asserts with normative predicates)."""
    for pred in NORMATIVE_HEADS:
        if re.search(rf"asserts\([^,]+,\s*{pred}\s*\(", code):
            return True
    return False


def has_madrega_requiring_assertion(code: str) -> bool:
    """Check if file has assertions that require @madrega (issur/chiyuv only).

    Heter and sakana don't have a madrega level parameter, so
    rules asserting only those don't need @madrega.
    """
    for pred in MADREGA_REQUIRED_HEADS:
        if re.search(rf"asserts\([^,]+,\s*{pred}\s*\(", code):
            return True
    return False


def check_declare_completeness(content: str, code: str, registry: set[str]) -> list[str]:
    """Check that all predicate heads have @declare or are in registry.

    If the registry is empty (base.yaml not found in any candidate — typical
    for a standalone plugin install outside the main mistaber repo), skip
    this check entirely. An empty registry would otherwise mark every
    predicate as undeclared, making the hook unusable outside our monorepo.
    """
    if not registry:
        return []

    issues = []
    heads = extract_predicate_heads(code)
    declared = extract_declared_predicates(content)

    for pred in sorted(heads):
        if pred in SYSTEM_PREDICATES:
            continue
        if pred in registry:
            continue
        if pred in declared:
            continue
        issues.append(
            f"Predicate '{pred}' is defined but has no @declare directive and "
            f"is not in base.yaml. Add: @declare({pred}, [...], "
            f'hebrew="...", english="...")'
        )
    return issues


def check_encoding_note(content: str, file_path: str) -> list[str]:
    """Check that corpus files have at least one @encoding_note."""
    if not is_corpus_file(file_path):
        return []
    if "@encoding_note" in content:
        return []
    return [
        "@encoding_note is required in corpus files. Add at least one "
        '@encoding_note("...") to document encoding rationale.'
    ]


def check_rule_metadata(content: str, code: str) -> list[str]:
    """Check that normative assertions have proper rule metadata.

    Accepts EITHER directive-based (@rule/@makor/@madrega) OR
    raw ASP facts (rule()/makor()/madrega()/scope()).
    """
    issues = []

    if not has_normative_assertion(code):
        return []

    # Collect all rule IDs from both directives and raw facts
    directive_rules = set(extract_rule_directives(content))
    raw_rules = extract_raw_rule_facts(code)
    all_rules = directive_rules | raw_rules

    if not all_rules:
        issues.append(
            "File contains normative assertions (asserts with issur/heter/etc.) "
            "but no rule metadata. Add @rule(r_id) directives or rule(r_id). facts."
        )
        return issues

    # Check makor: from @makor directives or raw makor() facts
    has_makor_directive = "@makor(" in content
    raw_makor_rules = extract_raw_makor_rules(code)
    rules_with_makor = raw_makor_rules  # raw facts
    # For directive-based: if @makor appears, we trust the parser to attach it
    # to the correct block — just check that SOME makor exists
    rules_without_makor = set()
    for rule_id in all_rules:
        if rule_id not in rules_with_makor and not has_makor_directive:
            rules_without_makor.add(rule_id)

    for rule_id in sorted(rules_without_makor):
        issues.append(
            f"Rule '{rule_id}' has no @makor source citation. "
            f'Add @makor([sa("yd:...")]) or makor({rule_id}, sa("...")).'
        )

    # Check madrega: only required if file has issur/chiyuv assertions
    # (heter and sakana don't have a madrega level parameter)
    # We can't map individual rule IDs to their specific assertions from
    # raw text, so we just require that SOME madrega exists in the file
    # when it has madrega-requiring assertions.
    if has_madrega_requiring_assertion(code):
        has_madrega_directive = "@madrega(" in content
        raw_madrega_rules = extract_raw_madrega_rules(code)
        if not has_madrega_directive and not raw_madrega_rules:
            issues.append(
                "File contains issur/chiyuv assertions but no @madrega metadata. "
                "Add @madrega(level) directives or madrega(rule_id, level). facts "
                "for rules that assert issur/chiyuv."
            )

    return issues


def check_show_directives(content: str, file_path: str) -> list[str]:
    """Check that corpus files include @show directives for xclingo traces."""
    if not is_corpus_file(file_path):
        return []
    # Only enforce on seif files (not base.hll which has shared definitions)
    if "base.hll" in file_path:
        return []
    if "@show(" in content:
        return []
    return [
        "@show directives required in corpus seif files for xclingo derivation traces. "
        "Add at minimum: @show(holds/2) and @show(asserts/2)"
    ]


def check_world_def(content: str, file_path: str) -> list[str]:
    """Check that world files have @world_def."""
    if not is_world_file(file_path):
        return []
    # Skip base.hll — it defines the accessibility rules, not a specific world
    if Path(file_path).name == "base.hll":
        return []
    if "@world_def(" in content:
        return []
    # Also accept raw world() + accessible() facts as equivalent
    if re.search(r"world\(\s*[a-z_]+\s*\)\.", content) and re.search(r"accessible\(", content):
        return []
    return [
        "World files require @world_def(world_name, parent) directive "
        "to register the world in the ontology."
    ]


def validate_madrega_values(content: str) -> list[str]:
    """Validate that @madrega values are valid."""
    issues = []
    # Check directive form
    for m in re.finditer(r"@madrega\(\s*([a-z_][a-z0-9_]*)\s*\)", content):
        level = m.group(1)
        if level not in VALID_MADREGA:
            issues.append(
                f"Invalid @madrega value '{level}'. "
                f"Valid values: {', '.join(sorted(VALID_MADREGA))}"
            )
    # Check raw fact form
    for m in re.finditer(r"madrega\(\s*[a-z_]+\s*,\s*([a-z_]+)\s*\)\.", content):
        level = m.group(1)
        if level not in VALID_MADREGA:
            issues.append(
                f"Invalid madrega level '{level}'. Valid values: {', '.join(sorted(VALID_MADREGA))}"
            )
    return issues


def validate_worlds(code: str) -> list[str]:
    """Validate that all referenced worlds are known."""
    issues = []
    for m in re.finditer(r"(?:asserts|override)\(\s*([a-z_]+)\s*,", code):
        world = m.group(1)
        if world not in VALID_WORLDS:
            issues.append(f"Unknown world '{world}' in assertion/override.")
    for m in re.finditer(r"scope\(\s*[a-z_]+\s*,\s*([a-z_]+)\s*\)\.", code):
        world = m.group(1)
        if world not in VALID_WORLDS:
            issues.append(f"Unknown world '{world}' in scope() fact.")
    return issues


def main():
    """Main hook execution."""
    tool_input = sys.argv[1] if len(sys.argv) > 1 else "{}"

    try:
        data = json.loads(tool_input)
    except json.JSONDecodeError:
        data = {}

    file_path = data.get("file_path", "")
    content = data.get("content", "")

    # Handle Edit tool input: validate the new content being added
    if not content and "new_string" in data:
        content = data.get("new_string", "")

    output = {"continue": True, "message": ""}

    # Only check .hll files in dsl/
    if not is_hll_in_dsl(file_path):
        print(json.dumps(output))
        return 0

    if not content:
        print(json.dumps(output))
        return 0

    # Strip comments for code analysis
    code = strip_comments(content)

    # Load predicate registry
    registry = load_registry_predicates()

    # Run all enforcement checks
    all_issues = []

    # 1. @declare for undeclared predicate heads
    all_issues.extend(check_declare_completeness(content, code, registry))

    # 2. @encoding_note in corpus files
    all_issues.extend(check_encoding_note(content, file_path))

    # 3. Rule metadata (makor + madrega) for normative assertions
    all_issues.extend(check_rule_metadata(content, code))

    # 4. @world_def in world files
    all_issues.extend(check_world_def(content, file_path))

    # 5. Valid madrega values
    all_issues.extend(validate_madrega_values(content))

    # 6. Valid world references
    all_issues.extend(validate_worlds(code))

    # 7. @show directives in corpus files
    all_issues.extend(check_show_directives(content, file_path))

    if all_issues:
        output["continue"] = False
        issues_text = "\n".join(f"  - {issue}" for issue in all_issues)
        output["message"] = (
            f"BLOCKED: HLL Encoding Validation Failed\n\n"
            f"File: {file_path}\n\n"
            f"Issues ({len(all_issues)}):\n{issues_text}\n\n"
            "Requirements:\n"
            "- Every predicate head needs @declare or must exist in base.yaml\n"
            "- Corpus files need at least one @encoding_note\n"
            "- Normative rules need @rule + @makor + @madrega (directive or raw ASP)\n"
            "- World files need @world_def\n"
            "- Madrega values must be: d_oraita, d_rabanan, minhag, chumra\n"
            "- All worlds must be valid: base, mechaber, rema, gra, etc."
        )
        print(json.dumps(output))
        return 2

    # Passed — report summary
    heads = extract_predicate_heads(code)
    declared = extract_declared_predicates(content)
    rules = set(extract_rule_directives(content)) | extract_raw_rule_facts(code)
    output["message"] = (
        f"Encoding guard passed: "
        f"{len(heads)} predicates, {len(declared)} @declare, {len(rules)} rules"
    )
    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
