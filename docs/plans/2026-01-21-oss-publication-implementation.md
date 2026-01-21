# OSS Publication Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Prepare Mistaber for open source publication with proper packaging, licensing, and CI/CD.

**Architecture:** Rename `mistaber/` package to `mistaber/`, add Python packaging (pyproject.toml), Apache 2.0 license, contributor documentation, and GitHub Actions CI.

**Tech Stack:** Python 3.10+, hatchling (build), ruff (lint), mypy (types), pytest (tests), GitHub Actions (CI)

---

## Task 1: Rename Package Directory

**Files:**
- Rename: `mistaber/` → `mistaber/`

**Step 1: Rename the directory**

```bash
cd /home/dev/prj/hsrs
mv core mistaber
```

**Step 2: Verify directory renamed**

Run: `ls -la /home/dev/prj/hsrs/mistaber`
Expected: Directory listing shows cli/, dsl/, engine/, ontology/, corpus/

**Step 3: Commit**

```bash
git add -A
git commit -m "refactor: rename mistaber/ to mistaber/ for package naming"
```

---

## Task 2: Update Internal Imports in mistaber/

**Files:**
- Modify: All `.py` files in `mistaber/` (replace `from mistaber.` → `from mistaber.`)

**Step 1: Update imports with sed**

```bash
cd /home/dev/prj/hsrs
find mistaber -name "*.py" -exec sed -i 's/from core\./from mistaber./g' {} +
find mistaber -name "*.py" -exec sed -i 's/import core\./import mistaber./g' {} +
```

**Step 2: Verify changes**

Run: `grep -r "from core\." mistaber/ | wc -l`
Expected: 0 (no remaining old imports)

Run: `grep -r "from mistaber\." mistaber/ | head -5`
Expected: Shows updated imports

**Step 3: Commit**

```bash
git add mistaber/
git commit -m "refactor: update internal imports core -> mistaber"
```

---

## Task 3: Update Test Imports

**Files:**
- Modify: All `.py` files in `tests/` (18 files with 32 occurrences)

**Step 1: Update test imports**

```bash
cd /home/dev/prj/hsrs
find tests -name "*.py" -exec sed -i 's/from core\./from mistaber./g' {} +
find tests -name "*.py" -exec sed -i 's/import core\./import mistaber./g' {} +
```

**Step 2: Verify changes**

Run: `grep -r "from core\." tests/ | wc -l`
Expected: 0

**Step 3: Commit**

```bash
git add tests/
git commit -m "refactor: update test imports core -> mistaber"
```

---

## Task 4: Update Documentation References

**Files:**
- Modify: All `.md` files in `docs/` and `examples/`

**Step 1: Update documentation imports**

```bash
cd /home/dev/prj/hsrs
find docs -name "*.md" -exec sed -i 's/from core\./from mistaber./g' {} +
find docs -name "*.md" -exec sed -i 's/core\//mistaber\//g' {} +
find examples -name "*.md" -exec sed -i 's/from core\./from mistaber./g' {} +
find examples -name "*.md" -exec sed -i 's/core\//mistaber\//g' {} +
find examples -name "*.py" -exec sed -i 's/from core\./from mistaber./g' {} +
```

**Step 2: Verify changes**

Run: `grep -r "from core\." docs/ examples/ | wc -l`
Expected: 0 (or minimal plan files with historical references)

**Step 3: Commit**

```bash
git add docs/ examples/
git commit -m "docs: update references core -> mistaber"
```

---

## Task 5: Create pyproject.toml

**Files:**
- Create: `pyproject.toml`

**Step 1: Create pyproject.toml**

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
    "halacha",
    "jewish-law",
    "computational-halacha",
    "talmud",
    "shulchan-aruch",
    "symbolic-ai",
    "answer-set-programming",
    "asp",
    "clingo",
    "formal-methods",
    "formal-verification",
    "kripke-semantics",
    "modal-logic",
    "deontic-logic",
    "non-monotonic-reasoning",
    "knowledge-representation",
    "legal-reasoning",
    "normative-systems",
    "multi-agent-reasoning",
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
dependencies = [
    "clingo>=5.6.0",
    "click>=8.0.0",
    "lark>=1.1.0",
    "pyyaml>=6.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "pytest-cov>=4.0",
    "mypy>=1.0",
    "ruff>=0.1.0",
]
explain = ["xclingo>=1.0"]

[project.scripts]
mistaber = "mistaber.cli:main"

[project.urls]
Homepage = "https://github.com/brainyblaze/mistaber"
Documentation = "https://github.com/brainyblaze/mistaber#readme"
Repository = "https://github.com/brainyblaze/mistaber.git"
Issues = "https://github.com/brainyblaze/mistaber/issues"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["mistaber"]

[tool.ruff]
line-length = 100
target-version = "py310"

[tool.ruff.lint]
select = ["E", "F", "I", "W"]
ignore = ["E501"]

[tool.mypy]
python_version = "3.10"
warn_return_any = true
warn_unused_ignores = true
ignore_missing_imports = true

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --tb=short"
```

**Step 2: Verify pyproject.toml is valid**

Run: `python -c "import tomllib; tomllib.load(open('pyproject.toml', 'rb'))"`
Expected: No errors

**Step 3: Install package in editable mode**

Run: `pip install -e ".[dev]"`
Expected: Successfully installed mistaber and dev dependencies

**Step 4: Verify CLI works**

Run: `mistaber --help`
Expected: Shows help with query, compare, analyze, explain, machloket commands

**Step 5: Commit**

```bash
git add pyproject.toml
git commit -m "build: add pyproject.toml for Python packaging"
```

---

## Task 6: Run Tests After Refactoring

**Files:** None (verification only)

**Step 1: Run full test suite**

Run: `pytest`
Expected: 493+ tests pass (2 skipped expected)

**Step 2: If tests fail, fix import issues**

Check error messages for remaining `core.` imports and fix them.

**Step 3: Commit any fixes**

```bash
git add -A
git commit -m "fix: resolve remaining import issues after rename"
```

---

## Task 7: Create LICENSE File

**Files:**
- Create: `LICENSE`

**Step 1: Create Apache 2.0 license**

Write the full Apache 2.0 license text with:
- Copyright 2026 BrainyBlaze Dynamics Inc.

**Step 2: Commit**

```bash
git add LICENSE
git commit -m "docs: add Apache 2.0 license"
```

---

## Task 8: Create CONTRIBUTING.md

**Files:**
- Create: `CONTRIBUTING.md`

**Step 1: Create contributing guide**

```markdown
# Contributing to Mistaber

Welcome! We appreciate your interest in contributing to Mistaber, the formal symbolic reasoning system for computational halacha.

## Ways to Contribute

- 🐛 **Report bugs** - Open an issue describing the problem
- 💡 **Suggest features** - Open an issue with your idea
- 📖 **Improve documentation** - Fix typos, add examples, clarify explanations
- 🧪 **Add tests** - Increase coverage for edge cases
- 🔧 **Submit code** - Fix bugs or implement features

## Development Setup

### Prerequisites

- Python 3.10 or higher
- [Clingo](https://potassco.org/clingo/) ASP solver (5.6.0+)

### Installation

```bash
# Clone the repository
git clone https://github.com/brainyblaze/mistaber.git
cd mistaber

# Install in development mode with dev dependencies
pip install -e ".[dev]"

# Verify installation
mistaber --help
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific module tests
pytest tests/engine/

# Run with coverage
pytest --cov=mistaber

# Stop on first failure (useful for debugging)
pytest -x --tb=short
```

### Code Quality Checks

```bash
# Linting
ruff check .

# Auto-fix linting issues
ruff check . --fix

# Type checking
mypy mistaber/
```

## Pull Request Process

1. **Fork** the repository on GitHub
2. **Clone** your fork locally
3. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. **Make your changes** with tests
5. **Run quality checks**:
   ```bash
   pytest && ruff check . && mypy mistaber/
   ```
6. **Commit** with a clear message following [Conventional Commits](https://www.conventionalcommits.org/):
   - `feat: add new feature`
   - `fix: resolve bug in X`
   - `docs: update README`
   - `refactor: restructure module Y`
   - `test: add tests for Z`
7. **Push** to your fork and open a Pull Request

## Code Style

- **Line length**: 100 characters maximum
- **Type hints**: Required for all public functions
- **Docstrings**: Required for public modules, classes, and functions
- **Imports**: Sorted by ruff (stdlib, third-party, local)
- **Follow existing patterns** in the codebase

## Domain Knowledge

Mistaber deals with halachic (Jewish legal) reasoning. If you're unfamiliar with the domain:

- **[docs/formal/](docs/formal/)** - Formal foundations (modal logic, Kripke semantics)
- **[docs/guides/tutorials/](docs/guides/tutorials/)** - Step-by-step tutorials
- **[docs/overview/](docs/overview/)** - Project overview and concepts

Don't worry if you're not a halacha expert! Many contributions (tests, documentation, tooling) don't require deep domain knowledge.

## Commit Message Guidelines

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `build`, `ci`, `chore`

Examples:
- `feat(engine): add support for sfek sfeika resolution`
- `fix(cli): handle missing ontology path gracefully`
- `docs(tutorials): add machloket encoding example`

## Questions?

- Open an issue with the **"question"** label
- Check existing [discussions](https://github.com/brainyblaze/mistaber/discussions) (if enabled)

## Code of Conduct

Please read and follow our [Code of Conduct](CODE_OF_CONDUCT.md).

---

Thank you for contributing to Mistaber! 🙏
```

**Step 2: Commit**

```bash
git add CONTRIBUTING.md
git commit -m "docs: add CONTRIBUTING.md"
```

---

## Task 9: Create CODE_OF_CONDUCT.md

**Files:**
- Create: `CODE_OF_CONDUCT.md`

**Step 1: Create Contributor Covenant 2.1**

Use the standard Contributor Covenant 2.1 text with contact email: levi@brainyblaze.com

**Step 2: Commit**

```bash
git add CODE_OF_CONDUCT.md
git commit -m "docs: add Contributor Covenant code of conduct"
```

---

## Task 10: Create GitHub Workflow

**Files:**
- Create: `.github/workflows/ci.yml`

**Step 1: Create directory**

```bash
mkdir -p .github/workflows
```

**Step 2: Create CI workflow**

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  lint:
    name: Lint
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install ruff
        run: pip install ruff

      - name: Run ruff check
        run: ruff check .

      - name: Run ruff format check
        run: ruff format --check .

  type-check:
    name: Type Check
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -e ".[dev]"

      - name: Run mypy
        run: mypy mistaber/ --ignore-missing-imports

  test:
    name: Test (Python ${{ matrix.python-version }})
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.10", "3.11", "3.12"]

    steps:
      - uses: actions/checkout@v4

      - name: Set up Python ${{ matrix.python-version }}
        uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -e ".[dev]"

      - name: Run tests
        run: pytest --tb=short -q
```

**Step 3: Commit**

```bash
git add .github/
git commit -m "ci: add GitHub Actions workflow for lint, type-check, test"
```

---

## Task 11: Create GitHub Issue Templates

**Files:**
- Create: `.github/ISSUE_TEMPLATE/bug_report.md`
- Create: `.github/ISSUE_TEMPLATE/feature_request.md`

**Step 1: Create directory**

```bash
mkdir -p .github/ISSUE_TEMPLATE
```

**Step 2: Create bug report template**

```markdown
---
name: Bug Report
about: Report a bug to help us improve Mistaber
title: "[BUG] "
labels: bug
assignees: ''
---

## Description

A clear and concise description of the bug.

## To Reproduce

Steps to reproduce the behavior:

1. Run command: `mistaber ...`
2. With input/scenario: ...
3. See error: ...

## Expected Behavior

What you expected to happen.

## Actual Behavior

What actually happened. Include error messages if applicable.

## Environment

- **OS**: [e.g., Ubuntu 22.04, macOS 14, Windows 11]
- **Python version**: [e.g., 3.11.5]
- **Mistaber version**: [e.g., 0.3.0]
- **Clingo version**: [e.g., 5.6.2]

## Additional Context

- Relevant ontology files or scenarios
- Stack traces
- Screenshots (if applicable)

## Possible Solution (optional)

If you have ideas on how to fix this.
```

**Step 3: Create feature request template**

```markdown
---
name: Feature Request
about: Suggest an idea for Mistaber
title: "[FEATURE] "
labels: enhancement
assignees: ''
---

## Problem Statement

What problem does this feature solve? What's the use case?

## Proposed Solution

How should this feature work? Be as specific as possible.

## Alternatives Considered

What other approaches have you considered? Why is your proposed solution better?

## Domain Context (if applicable)

If this relates to halachic reasoning:
- Relevant sources (SA, Rema, Shach, etc.)
- Reasoning patterns involved
- Example scenarios

## Additional Context

- Mockups or examples
- Related issues or discussions
- Priority/importance to your use case
```

**Step 4: Commit**

```bash
git add .github/ISSUE_TEMPLATE/
git commit -m "ci: add GitHub issue templates for bugs and features"
```

---

## Task 12: Create Pull Request Template

**Files:**
- Create: `.github/PULL_REQUEST_TEMPLATE.md`

**Step 1: Create PR template**

```markdown
## Summary

Brief description of what this PR does.

## Type of Change

- [ ] 🐛 Bug fix (non-breaking change that fixes an issue)
- [ ] ✨ New feature (non-breaking change that adds functionality)
- [ ] 💥 Breaking change (fix or feature that would cause existing functionality to change)
- [ ] 📖 Documentation (changes to documentation only)
- [ ] 🔧 Refactoring (no functional changes)
- [ ] 🧪 Tests (adding or updating tests)

## Changes Made

- Change 1
- Change 2
- ...

## Checklist

- [ ] My code follows the project's style guidelines
- [ ] I have run `ruff check .` and fixed any issues
- [ ] I have run `mypy mistaber/` and addressed any type errors
- [ ] I have added tests that prove my fix/feature works
- [ ] All tests pass (`pytest`)
- [ ] I have updated documentation if needed
- [ ] My commits follow the [Conventional Commits](https://www.conventionalcommits.org/) format

## Related Issues

Fixes #(issue number)

## Testing Notes

How can reviewers test this change?

## Screenshots (if applicable)

Add screenshots for UI changes or visual output.
```

**Step 2: Commit**

```bash
git add .github/PULL_REQUEST_TEMPLATE.md
git commit -m "ci: add pull request template"
```

---

## Task 13: Update README.md

**Files:**
- Modify: `README.md`

**Step 1: Add badges at top (after title)**

Add after line 1:

```markdown
[![CI](https://github.com/brainyblaze/mistaber/actions/workflows/ci.yml/badge.svg)](https://github.com/brainyblaze/mistaber/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
```

**Step 2: Update GitHub URL**

Replace: `https://github.com/your-org/mistaber.git`
With: `https://github.com/brainyblaze/mistaber.git`

**Step 3: Update CLI examples**

Replace all `hsrs` commands with `mistaber`:
- `hsrs -o ./mistaber/ontology` → `mistaber -o ./mistaber/ontology`

**Step 4: Update paths in examples**

Replace: `./mistaber/ontology` → `./mistaber/ontology`

**Step 5: Update License section**

Replace placeholder with:
```markdown
## License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.
```

**Step 6: Update Contributing section**

Replace placeholder with:
```markdown
## Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details on:

- Setting up the development environment
- Running tests and quality checks
- Submitting pull requests
- Code style guidelines

Please read our [Code of Conduct](CODE_OF_CONDUCT.md) before contributing.
```

**Step 7: Commit**

```bash
git add README.md
git commit -m "docs: update README with badges, URLs, and contribution info"
```

---

## Task 14: Update CHANGELOG.md

**Files:**
- Modify: `CHANGELOG.md`

**Step 1: Add v0.3.0 release entry**

Add at top after header:

```markdown
## [0.3.0] - 2026-01-21

### Added
- Apache 2.0 open source license
- `pyproject.toml` for modern Python packaging
- `CONTRIBUTING.md` with development setup guide
- `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1)
- GitHub Actions CI workflow (lint, type-check, test)
- GitHub issue and PR templates

### Changed
- Renamed package from `core` to `mistaber` for PyPI distribution
- CLI command changed from `hsrs` to `mistaber`
- Updated all documentation with new package name and paths

### Fixed
- Float positioning for all tables and figures in paper
```

**Step 2: Commit**

```bash
git add CHANGELOG.md
git commit -m "docs: update CHANGELOG for v0.3.0 OSS release"
```

---

## Task 15: Final Verification

**Files:** None (verification only)

**Step 1: Verify package installs**

```bash
pip install -e ".[dev]"
```
Expected: Success

**Step 2: Verify CLI works**

```bash
mistaber --help
mistaber -o ./mistaber/ontology query "world(X)"
```
Expected: Help displayed, query returns worlds

**Step 3: Run full test suite**

```bash
pytest
```
Expected: 493+ tests pass

**Step 4: Run linting**

```bash
ruff check .
```
Expected: No errors (or acceptable warnings only)

**Step 5: Run type checking**

```bash
mypy mistaber/ --ignore-missing-imports
```
Expected: No errors (or minimal acceptable ones)

---

## Task 16: Create Release Tag

**Files:** None (git operations only)

**Step 1: Ensure all changes committed**

```bash
git status
```
Expected: "nothing to commit, working tree clean"

**Step 2: Create annotated tag**

```bash
git tag -a v0.3.0 -m "v0.3.0: Open Source Release

- Apache 2.0 license
- Python packaging (pyproject.toml)
- GitHub Actions CI
- Contributing documentation
- Package renamed to mistaber"
```

**Step 3: Verify tag**

```bash
git tag -l -n1
```
Expected: Shows v0.3.0 with message

---

## Success Criteria Checklist

- [ ] `pip install -e .` works
- [ ] `mistaber --help` displays commands
- [ ] `mistaber -o ./mistaber/ontology query "world(X)"` returns results
- [ ] All 493+ tests pass
- [ ] `ruff check .` passes
- [ ] `mypy mistaber/` has no critical errors
- [ ] All README links work
- [ ] LICENSE file exists with Apache 2.0
- [ ] CONTRIBUTING.md exists
- [ ] CODE_OF_CONDUCT.md exists
- [ ] .github/workflows/ci.yml exists
- [ ] Git tag v0.3.0 created
