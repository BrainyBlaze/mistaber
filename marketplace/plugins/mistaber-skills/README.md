# mistaber-skills

Claude Code plugin for systematic halacha encoding into the [Mistaber](https://github.com/BrainyBlaze/mistaber) formal reasoning system.

[![CI](https://github.com/BrainyBlaze/mistaber/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/BrainyBlaze/mistaber/actions/workflows/ci.yml)
[![Documentation](https://img.shields.io/badge/docs-latest-blue.svg)](https://docs.mistaber.ai/)

## Overview

**mistaber-skills** provides an AI-assisted workflow for encoding halachic content into Mistaber's formal ontology. The plugin enforces a structured, checkpoint-based pipeline that ensures quality through human review at every phase.

### The Encoding Pipeline

```
Seif Reference → corpus-prep → hll-encode → validate → review → commit
                     ↓              ↓            ↓          ↓
                [CHECKPOINT]  [CHECKPOINT]  [CHECKPOINT]  [CHECKPOINT]
                Human review  Human review  Human review  Final approval
```

## Features

| Component | Count | Purpose |
|-----------|-------|---------|
| **Skills** | 6 | Guided workflows for each encoding phase |
| **Hooks** | 11 | Enforcement of workflow rules and quality gates |
| **Agents** | 1 | Read-only validator subagent |
| **MCP server** | 1 | `mistaber` — session state wrappers + engine CLI wrappers |
| **Slash commands** | 3 | `/mistaber-doctor`, `/mistaber-review-copilot`, `/mistaber-sync-docs` |

### Skills

| Skill | Purpose |
|-------|---------|
| `using-mistaber` | **Entry point** - Complete workflow guide and pipeline overview |
| `corpus-prep` | Fetch and organize source texts from Sefaria |
| `hll-encode` | Transform sources to HLL/ASP rules |
| `validate` | Compile rules and run test suites |
| `review` | Generate review package for human approval |
| `commit` | Finalize encoding and create git commit |

### Hooks

| Hook | Event | Purpose |
|------|-------|---------|
| `session-init` | SessionStart | Initialize encoding session state |
| `phase-gate` | PreToolUse | Enforce phase ordering |
| `encoding-guard` | PreToolUse | Validate HLL syntax before writing |
| `sefaria-logger` | PostToolUse | Log all Sefaria MCP calls |
| `validation-handler` | PostToolUse | Process test results |
| `checkpoint-enforcement` | Stop | Require checkpoint approvals |
| `git-commit-guard` | PreToolUse | Prevent commits without review approval |

### Agents

| Agent | Purpose |
|-------|---------|
| `encoding-orchestrator` | Coordinate the full encoding workflow autonomously |

## Installation

### Prerequisites

- [Claude Code](https://claude.ai/code) CLI installed
- A running [Mistaber dashboard](https://github.com/BrainyBlaze/mistaber) is
  **recommended** — without it, the phase-gate and git-commit-guard hooks
  fall back to warn-and-pass mode and the interactive checkpoint flow is
  unavailable.
- Sefaria MCP endpoints: the repo-root `.mcp.json` registers the public
  `sefaria-texts` and `sefaria-developers` MCP servers. For standalone plugin
  installs outside the main mistaber repo, add those yourself.

### Install the Plugin

Canonical, marketplace-style install from a clone of the upstream repo:

```bash
git clone https://github.com/BrainyBlaze/mistaber.git
cd mistaber
claude plugins add ./marketplace/plugins/mistaber-skills
```

### Verify Installation

```bash
claude plugins list
# Should show: mistaber-skills
```

## Quick Start

Start an encoding session:

```bash
claude "I want to encode YD 87:3"
```

Claude will:
1. Activate the `corpus-prep` skill
2. Fetch sources from Sefaria
3. Present the corpus report for your review
4. Guide you through the full pipeline with checkpoints

### Example Session

```
You: I want to encode YD 87:3

Claude: I'll help you encode Yoreh Deah 87:3 (fish and dairy).
        Starting corpus preparation...

        ═══════════════════════════════════════════
                    CORPUS PREPARATION REPORT
                           YD 87:3
        ═══════════════════════════════════════════

        PRIMARY SOURCE
        ───────────────────────────────────────────
        Reference: Shulchan Arukh, Yoreh De'ah 87:3
        Hebrew: אין לאכול דגים בחלב מפני הסכנה
        Translation: One should not eat fish with milk due to danger

        CHECKPOINT 1: Please review the corpus report.
        Type "approved" to continue to HLL encoding.

You: approved

Claude: Proceeding to HLL encoding...
```

## Documentation

- **[Main Mistaber Docs](https://docs.mistaber.ai/)** - Complete documentation
- **[Encoding Workflow Guide](https://docs.mistaber.ai/encoding/)** - Step-by-step encoding guide
- **[Plugin Documentation](https://docs.mistaber.ai/plugin/)** - Detailed plugin docs
- **[Encoding Guidelines](https://docs.mistaber.ai/guidelines/)** - Quality standards

### Tutorials

- [Your First Encoding](https://docs.mistaber.ai/tutorials/encoding/01-your-first-encoding/) - Complete walkthrough
- [Handling Machloket](https://docs.mistaber.ai/tutorials/encoding/02-handling-machloket/) - Encoding disputes
- [Testing Strategies](https://docs.mistaber.ai/tutorials/encoding/04-testing-strategies/) - Test coverage

## Technical Details

### Kripke Worlds

The plugin supports Mistaber's 7-world hierarchy:

```
base (Shulchan Aruch)
├── mechaber (Sefardi)
│   └── sefardi_yo (Yalkut Yosef)
├── rema (Ashkenazi)
│   ├── ashk_mb (Mishnah Berurah)
│   └── ashk_ah (Aruch HaShulchan)
└── gra (Vilna Gaon)
    └── ashk_ah (shared)
```

### Override Semantics

Overrides use **descriptive values**, never `invalid`:

```prolog
% CORRECT
override(dag_bechalav_is_sakana, mechaber, sakana_fish_dairy).
override(dag_bechalav_is_sakana, rema, no_sakana).

% WRONG - never use 'invalid'
% override(some_rule, world, invalid).
```

### Rule Naming

Rules use **topic-based naming**, not siman-seif:

```prolog
% CORRECT
r_bb_dag_sakana        % fish danger rule
r_bb_beheima_achiila  % meat eating rule

% WRONG
% r_87_3  % siman-seif based
```

## Configuration

### Session State

The plugin manages session state through the dashboard API. Environment variables configure the API connection:

```
MISTABER_SESSION_ID   - Active encoding session ID
MISTABER_API_KEY      - API key for agent authentication
MISTABER_API_BASE     - API base URL (default: http://localhost:8001)
```

Session state (phase, checkpoints, source chain, notes) is stored in the database and accessed via the `mistaber_client` library in hooks and skills.

### MCP Server

The plugin includes Sefaria MCP configuration in `.mcp.json`:

```json
{
  "mcpServers": {
    "sefaria-texts": {
      "command": "uvx",
      "args": ["mcp-sefaria"]
    }
  }
}
```

## Contributing

Contributions are welcome! Please see:

- [Contributing Guide](https://docs.mistaber.ai/development/contributing/)
- [Code of Conduct](https://docs.mistaber.ai/development/code-of-conduct/)

### Development

```bash
# Clone the repository
git clone https://github.com/BrainyBlaze/mistaber.git
cd mistaber

# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/

# Run linting
ruff check .
mypy .
```

## License

Apache License 2.0 - see [LICENSE](../../../LICENSE) for details.

## Support

- **Documentation**: [docs.mistaber.ai](https://docs.mistaber.ai/)
- **Issues**: [GitHub Issues](https://github.com/BrainyBlaze/mistaber/issues)
- **Email**: [levi@brainyblaze.com](mailto:levi@brainyblaze.com)
