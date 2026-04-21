# Mistaber

[![CI](https://github.com/BrainyBlaze/mistaber/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/BrainyBlaze/mistaber/actions/workflows/ci.yml)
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
git clone https://github.com/BrainyBlaze/mistaber.git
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
# from the repo root
claude plugins add ./marketplace/plugins/mistaber-skills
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

## Further reading

- Website: <https://mistaber.ai/>
- Academic paper: [`paper/main.pdf`](paper/main.pdf) — formal background on multi-world halachic encoding.
- [`CLAUDE.md`](CLAUDE.md) — the project charter that every AI agent and human contributor follows.
- [`ROADMAP.md`](ROADMAP.md) — near-term direction and milestones.
- [`docs/explanation/glossary.md`](docs/explanation/glossary.md) — halachic terms, HLL directives, and Kripke semantics vocabulary used throughout the project.
- [`docs/reference/graphql.md`](docs/reference/graphql.md) + [`docs/reference/mcp-tools.md`](docs/reference/mcp-tools.md) — dashboard GraphQL + plugin MCP tool references.
- [`docs/human-reviewer-checklist.md`](docs/human-reviewer-checklist.md) — per-phase human reviewer checklist (RU version also shipped).
- [`docs/release-readiness-audit.md`](docs/release-readiness-audit.md) — release-readiness findings and remediation worklist.

## How to cite

If you use Mistaber in academic work, see [`CITATION.cff`](CITATION.cff) for the canonical BibTeX. A copy of the paper is in `paper/main.pdf`.

## Attribution

Mistaber uses Hebrew halachic source text fetched via [Sefaria](https://www.sefaria.org/)'s public MCP server and public API. Classical rabbinic texts are in the public domain; modern English translations on Sefaria are licensed per-translation (see each corpus-sources YAML for the specific translation version). All direct HTTP access to Sefaria is forbidden by repo policy — see [`CLAUDE.md`](CLAUDE.md) and the `sefaria-guard` hook.

Third-party dependencies ship under their own licenses — see [`NOTICE`](NOTICE) for the full list.

## License & trademark

Code and tooling are licensed under Apache-2.0 — see [LICENSE](LICENSE).

The "Mistaber" name and the mem-tav (מ) logo are **not** part of the Apache-2.0 grant. See [TRADEMARK.md](TRADEMARK.md) for name-use policy.
