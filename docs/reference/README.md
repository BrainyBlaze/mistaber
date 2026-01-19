---
title: Reference Documentation Index
project: Mistaber
category: reference
version: 0.2.0
last_updated: 2026-01-19
---

# Reference Documentation Index

This directory contains the canonical reference documentation for **Mistaber** (the first formal symbolic reasoning system for computational halacha.

## Canonical Source Principle

Documentation in this directory follows the **canonical source principle**:

1. **Documentation is the source of truth** - These reference documents define the authoritative specification for Mistaber's APIs, predicates, rules, and behavior.

2. **Code implements documentation** - Implementation code should conform to what is documented here. When discrepancies arise, the documentation should be updated first, then the code aligned.

3. **Version tracking** - Each document includes a `version` field in its YAML header that tracks which version of Mistaber the documentation describes.

4. **Last updated timestamps** - The `last_updated` field indicates when the document was last reviewed and verified against the implementation.

## Reference Documents

| Document | Description |
|----------|-------------|
| [HLL Language Reference](hll-language-reference.md) | Complete specification of the Halachic Logic Language (HLL) DSL syntax, directives, and compilation |
| [Predicate Registry](predicate-registry.md) | Canonical registry of all predicates, sorts, and enumeration values |
| [ASP Rules Reference](asp-rules-reference.md) | Answer Set Programming patterns used in Mistaber's reasoning engine |
| [Python API Reference](python-api-reference.md) | Complete Python API documentation for the MistaberEngine class |
| [CLI Reference](cli-reference.md) | Command-line interface usage, commands, and options |

## Document Categories

### Language Specification
- **HLL Language Reference** - Syntax and semantics of the domain-specific language
- **Predicate Registry** - Type system and vocabulary definitions

### Implementation Reference
- **ASP Rules Reference** - Low-level ASP patterns and conventions
- **Python API Reference** - Programmatic interface documentation
- **CLI Reference** - Command-line tool usage

## Version Tracking

All reference documents include a YAML front matter header with version information:

```yaml
---
title: Document Title
project: Mistaber
category: reference
version: 0.2.0
last_updated: 2026-01-19
---
```

Version numbers follow semantic versioning:
- **Major version** (0.x.x): Breaking changes to APIs or semantics
- **Minor version** (x.2.x): New features, backward-compatible additions
- **Patch version** (x.x.0): Bug fixes and documentation corrections

## Contributing to Reference Documentation

When updating reference documentation:

1. **Verify against code** - Ensure documentation accurately reflects current implementation
2. **Update version** - Increment version number if specification changes
3. **Update timestamp** - Set `last_updated` to current date
4. **Cross-reference** - Update related documents if changes affect them
5. **Test examples** - Verify all code examples work as documented

## Naming Conventions

- File names use kebab-case: `hll-language-reference.md`
- All files in this directory are Markdown with YAML front matter
- Hebrew terms are transliterated with standard conventions (e.g., "halacha" not "halakha")
