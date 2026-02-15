# Mistaber

[![CI](https://github.com/BrainyBlaze/mistraber/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/BrainyBlaze/mistraber/actions/workflows/ci.yml)
[![Documentation](https://img.shields.io/badge/docs-online-blue.svg)](https://docs.mistaber.ai/)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

Mistaber is a formal reasoning system for computational halacha using ASP (Answer Set Programming) with Kripke-style multi-world semantics.

It supports query, comparison, and explanation of halachic conclusions under multiple authorities with provenance and uncertainty handling.

Mistaber is a research tool and does not replace human halachic decision-making.

## What it does

- Compiles `.hll` ontologies into ASP programs with strict validation.
- Represents worlds, endorsements, and interpretations as explicit logical structures.
- Resolves disputes (`machloket`) and tracks source provenance for each conclusion.
- Handles uncertainty (`safek`) with configurable resolution policies.
- Provides CLI and Python APIs for programmatic analysis.

## Project status

- Domain focus: Yoreh De'ah Kashrut, pilot coverage around simanim 87–92.
- Active core worlds include multiple authority branches and interpretation layers.
- Production hardening and security checks are in progress, with open-source release checks validated.

## Quick start

### Install

```bash
git clone https://github.com/BrainyBlaze/mistraber.git
cd mistaber
pip install -e .
```

### Run CLI examples

```bash
mistaber -o ./mistaber/ontology query "world(X)"

mistaber -o ./mistaber/ontology compare "holds(issur(achiila, M, Level), W)" \
  --worlds "mechaber,rema"

mistaber -o ./mistaber/ontology machloket "status(dag_chalav, X)"

mistaber -o ./mistaber/ontology explain "holds(heter(achiila, M), rema)" --world rema
```

### Python API example

```python
from pathlib import Path
from mistaber.engine import MistaberEngine

engine = MistaberEngine(Path("mistaber/ontology"))
worlds = engine.query("world(W)")
result = engine.analyze("food(milk).", world="mechaber")
print([w["W"] for w in worlds])
print(result["atoms"][:3])
```

## Documentation

- [Full documentation](https://docs.mistaber.ai/)
- [Getting started](https://docs.mistaber.ai/getting-started/what-is-mistaber/)
- [API reference](https://docs.mistaber.ai/reference/api/)
- [Encoding workflow](https://docs.mistaber.ai/encoding/)
- [Dashboard guide](https://docs.mistaber.ai/dashboard/)
- [Plugin documentation](https://docs.mistaber.ai/plugin/)

## Optional components

### Claude Code plugin

`mistaber-skills` provides an assisted halacha-encoding workflow with checkpoints and review gates.

```bash
claude plugins add ./mistaber-skills
```

### Dashboard

The optional dashboard provides a web IDE for ontology editing, session management, and interactive query tools.

```bash
cp .env.example .env
docker compose up -d --build
```

## Security and operations

- See [SECURITY.md](SECURITY.md) for reporting process and supported versions.
- See [AGENTS.md](AGENTS.md) for local workflow instructions.
- Configure all secrets through environment variables (never commit runtime credentials).

## Contributing

Please review:

- [Contributing guide](CONTRIBUTING.md)
- [Code of conduct](CODE_OF_CONDUCT.md)

Contributions should include tests and maintainers will review API and ontology consistency before merge.

## License

Apache-2.0, see [LICENSE](LICENSE).
