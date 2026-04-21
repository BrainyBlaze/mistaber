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
git clone https://github.com/BrainyBlaze/mistaber.git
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
- Check existing [discussions](https://github.com/BrainyBlaze/mistaber/discussions) (if enabled)

## Code of Conduct

Please read and follow our [Code of Conduct](https://github.com/BrainyBlaze/mistaber/blob/main/CODE_OF_CONDUCT.md).

---

Thank you for contributing to Mistaber! 🙏
