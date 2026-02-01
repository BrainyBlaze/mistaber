# Open Source Publication Design

**Date**: 2026-01-21
**Status**: Approved
**Author**: Levi Dubrovin

## Overview

Prepare Mistaber for open source publication on GitHub with proper licensing, packaging, documentation, and CI/CD infrastructure.

## Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| License | Apache 2.0 | Patent protection for formal reasoning algorithms |
| Package name | `mistaber` | Matches branding, memorable |
| CLI command | `mistaber` | Consistent with package name |
| GitHub org | `brainyblaze` | BrainyBlaze Dynamics Inc. |
| Contributions | Open | Welcome community PRs |
| CI/CD | Full | Tests + type checking + linting |

## Files to Create

### 1. LICENSE
- Apache 2.0 full license text
- Copyright 2026 BrainyBlaze Dynamics Inc.

### 2. pyproject.toml
```toml
[project]
name = "mistaber"
version = "0.3.0"
description = "Formal symbolic reasoning system for computational halacha"
authors = [{ name = "Levi Dubrovin", email = "levi@brainyblaze.com" }]
license = { text = "Apache-2.0" }
readme = "README.md"
requires-python = ">=3.10"
keywords = [
    "halacha", "jewish-law", "computational-halacha", "talmud", "shulchan-aruch",
    "symbolic-ai", "answer-set-programming", "asp", "clingo", "formal-methods",
    "formal-verification", "kripke-semantics", "modal-logic", "deontic-logic",
    "non-monotonic-reasoning", "knowledge-representation", "legal-reasoning",
    "normative-systems", "multi-agent-reasoning",
]
classifiers = [
    "Development Status :: 4 - Beta",
    "Intended Audience :: Science/Research",
    "Topic :: Scientific/Engineering :: Artificial Intelligence",
    "License :: OSI Approved :: Apache Software License",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
]

[project.urls]
Homepage = "https://github.com/brainyblaze/mistaber"
Documentation = "https://github.com/brainyblaze/mistaber#readme"
Repository = "https://github.com/brainyblaze/mistaber.git"
Issues = "https://github.com/brainyblaze/mistaber/issues"

[project.scripts]
mistaber = "mistaber.cli:main"

[project.dependencies]
clingo = ">=5.6.0"
click = ">=8.0.0"
lark = ">=1.1.0"
pyyaml = ">=6.0"

[project.optional-dependencies]
dev = ["pytest>=7.0", "pytest-cov>=4.0", "mypy>=1.0", "ruff>=0.1.0"]
explain = ["xclingo>=1.0"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["mistaber"]

[tool.ruff]
line-length = 100
target-version = "py310"

[tool.mypy]
python_version = "3.10"
warn_return_any = true
warn_unused_ignores = true

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --tb=short"
```

### 3. CONTRIBUTING.md
- Development setup instructions
- Prerequisites (Python 3.10+, Clingo)
- Running tests and quality checks
- PR process and code style
- Domain knowledge resources

### 4. CODE_OF_CONDUCT.md
- Contributor Covenant 2.1

### 5. .github/workflows/ci.yml
- Test matrix: Python 3.10, 3.11, 3.12
- Jobs: lint, type-check, test
- Triggers: push to main, all PRs

### 6. .github/ISSUE_TEMPLATE/
- bug_report.md
- feature_request.md

### 7. .github/PULL_REQUEST_TEMPLATE.md
- Summary, type of change, checklist

## Files to Update

### README.md
- Replace `hsrs` → `mistaber` in all examples
- Update GitHub URL to `brainyblaze/mistaber`
- Add badges (CI, License, Python version)
- Fill in License section (Apache 2.0)
- Fill in Contributing section (link to CONTRIBUTING.md)

### Package Rename: mistaber/ → mistaber/
- Rename directory
- Update all internal imports (`from mistaber.` → `from mistaber.`)
- Update test imports
- Update documentation references

## Implementation Order

1. Rename `mistaber/` → `mistaber/` and fix all imports
2. Create `pyproject.toml`
3. Create `LICENSE`
4. Create `CONTRIBUTING.md`
5. Create `CODE_OF_CONDUCT.md`
6. Create `.github/` templates and workflows
7. Update `README.md`
8. Update `CHANGELOG.md` for v0.3.0
9. Run tests to verify everything works
10. Commit and tag v0.3.0

## Success Criteria

- [ ] `pip install -e .` works
- [ ] `mistaber --help` runs
- [ ] All 495 tests pass
- [ ] `ruff check .` passes
- [ ] `mypy mistaber/` passes (or has minimal errors)
- [ ] All documentation links work
