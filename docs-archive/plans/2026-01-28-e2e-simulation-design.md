# E2E Simulation Design: Full Production Pipeline Validation

**Date**: 2026-01-28
**Status**: Ready for Implementation
**Target**: Encode YD 89 (Waiting between meat and dairy) from scratch

## Overview

This simulation validates the complete Mistaber ecosystem by having a fresh Claude Code instance encode a new siman from scratch, using all installed skills and the validator dashboard.

### Key Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Workspace location | Fresh directory (`~/mistaber-e2e-test/`) | Simulates new user experience |
| Target siman | YD 89 (new, not existing) | True test of encoding from scratch |
| Automation approach | Fully automated via tmux | Reproducible, documented |
| Dashboard validation | Full browser automation (CDP) | Visual verification |
| Artifacts | Comprehensive with all evidence | Full reproduction capability |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR (main session)                       │
│                    Controls everything via Bash                      │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐      │
│  │  tmux: backend  │  │  tmux: frontend │  │  tmux: claude   │      │
│  │                 │  │                 │  │                 │      │
│  │  FastAPI :8000  │  │  Vite :5173     │  │  Claude CLI     │      │
│  │                 │  │                 │  │  (as user)      │      │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘      │
│           │                    │                    │                │
│           └────────────────────┼────────────────────┘                │
│                                │                                     │
│                    ┌───────────▼───────────┐                        │
│                    │   Chrome Browser      │                        │
│                    │   (CDP validation)    │                        │
│                    └───────────────────────┘                        │
│                                                                      │
│  Artifacts: ~/mistaber-e2e-test/artifacts/                          │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Setup Script Requirements

### Script Flags

| Flag | Purpose |
|------|---------|
| `--skip-clone` | Skip git clone (use existing repo path) |
| `--repo-path <path>` | Path to existing mistaber repo (default: clone fresh) |
| `--workspace <path>` | Custom workspace location (default: `~/mistaber-e2e-test`) |
| `--verbose` | Show detailed output for debugging |
| `--dry-run` | Print what would be done without executing |

### Phase 0: System Prerequisites Check

Check if required tools are installed. If missing, attempt to install or fail with clear instructions.

| Tool | Minimum Version | Check Command | Install Method |
|------|-----------------|---------------|----------------|
| Python | 3.11+ | `python3 --version` | OS package manager or pyenv |
| pip | latest | `pip --version` | Bundled with Python |
| Node.js | 20+ | `node --version` | nvm or OS package manager |
| npm | 10+ | `npm --version` | Bundled with Node.js |
| git | 2.0+ | `git --version` | OS package manager |
| tmux | 3.0+ | `tmux -V` | OS package manager |
| Claude CLI | latest | `claude --version` | npm install -g @anthropic-ai/claude-code |
| curl | any | `curl --version` | OS package manager (for health checks) |

**Behavior:**
- If tool exists and meets version: ✓ Skip, log "Found {tool} {version}"
- If tool missing: Attempt install, or fail with instructions
- If version too old: Warn and attempt upgrade

### Phase 1: Repository Setup

| Step | Action | Condition |
|------|--------|-----------|
| 1.1 | Create workspace root directory | Always |
| 1.2 | Clone mistaber repo from GitHub | If `--skip-clone` NOT set |
| 1.3 | Use existing repo at `--repo-path` | If `--skip-clone` IS set |
| 1.4 | Verify repo structure (check for mistaber/, dashboard/, marketplace/) | Always |

**Clone source:** `https://github.com/BrainyBlaze/mistaber.git` (or configured origin)

### Phase 2: Python Environment Setup

| Step | Action | Validation |
|------|--------|------------|
| 2.1 | Create Python venv in `{workspace}/venv/` | Directory exists |
| 2.2 | Activate venv | `which python` points to venv |
| 2.3 | Upgrade pip to latest | `pip --version` shows recent |
| 2.4 | Install mistaber package from repo | `mistaber --version` works |
| 2.5 | Install dashboard backend dependencies | All imports succeed |
| 2.6 | Install PyYAML (for plugin hooks) | `python -c "import yaml"` works |
| 2.7 | Install clingo (ASP solver) | `clingo --version` works |

### Phase 3: Node.js Environment Setup

| Step | Action | Validation |
|------|--------|------------|
| 3.1 | Navigate to dashboard/frontend/ | Directory exists |
| 3.2 | Run npm install | node_modules/ created |
| 3.3 | Verify build works | `npm run build` succeeds |

### Phase 4: Workspace Configuration

| Step | Action | Creates |
|------|--------|---------|
| 4.1 | Create workspace subdirectories | `encoding/`, `artifacts/`, `scripts/` |
| 4.2 | Create `.mcp.json` with Sefaria MCP config | `{workspace}/.mcp.json` |
| 4.3 | Initialize git repo in workspace | For encoding commits |

**Note:** Plugin installation is done in Phase 6 via marketplace, NOT via symlinks.

### Phase 5: Service Startup

| Step | Service | Port | tmux Pane |
|------|---------|------|-----------|
| 5.1 | Create tmux session `mistaber-e2e` | - | - |
| 5.2 | Start FastAPI backend | 8000 | Window 0, Pane 0 |
| 5.3 | Start Vite frontend | 5173 | Window 0, Pane 1 |
| 5.4 | Wait for services to initialize | - | 10 second delay |

### Phase 6: Plugin Installation via Marketplace

**IMPORTANT:** Plugins must be installed via marketplace, NOT via `--plugin-dir` or symlinks.

| Step | Action | Validation |
|------|--------|------------|
| 6.1 | Add local marketplace | `claude plugin marketplace add {repo}/marketplace` |
| 6.2 | Install plugin from marketplace | `claude plugin install mistaber-skills@mistaber-marketplace` |
| 6.3 | Verify plugin enabled | `claude plugin list` shows "✔ enabled" |
| 6.4 | Verify all 6 skills discovered | Skills appear in Claude's available skills |
| 6.5 | Test MCP connection to Sefaria | HTTP request to SSE endpoint succeeds |

**Why Marketplace Installation?**
- `--plugin-dir` only validates but does NOT load skills into Claude
- Marketplace installation properly registers skills for discovery
- Plugin structure: `marketplace/plugins/mistaber-skills/`

### Phase 7: Full Health Check

| Check | Method | Expected Result |
|-------|--------|-----------------|
| Python venv active | `which python` | Points to `{workspace}/venv/bin/python` |
| Mistaber installed | `mistaber --version` | Version string returned |
| Clingo installed | `clingo --version` | Version string returned |
| Backend health | `curl http://localhost:8000/health` | HTTP 200, JSON response |
| Frontend health | `curl http://localhost:5173` | HTTP 200, HTML response |
| Plugin installed | `claude plugin list` | Shows "mistaber-skills@mistaber-marketplace ✔ enabled" |
| Skills discovered | Start Claude, check skill list | All 6 skills available |
| MCP reachable | `curl https://mcp.sefaria.org/sse` | Connection established |
| Workspace structure | Check all directories exist | All present |

### Health Check Summary Output

```
═══════════════════════════════════════════════════════════════
                    MISTABER E2E SETUP COMPLETE
═══════════════════════════════════════════════════════════════

System Prerequisites:
  ✓ Python 3.11.4
  ✓ Node.js 20.10.0
  ✓ npm 10.2.3
  ✓ git 2.43.0
  ✓ tmux 3.4
  ✓ Claude CLI 1.0.x

Environment:
  ✓ Venv created and activated
  ✓ Mistaber 0.3.1 installed
  ✓ Clingo 5.6.2 installed
  ✓ Dashboard dependencies installed

Services:
  ✓ Backend running on http://localhost:8000
  ✓ Frontend running on http://localhost:5173

Plugin & MCP:
  ✓ mistaber-skills installed via marketplace
  ✓ All 6 skills discovered (using-mistaber, corpus-prep, hll-encode, validate, review, commit)
  ✓ encoding-orchestrator agent available
  ✓ Sefaria MCP server reachable

Workspace: ~/mistaber-e2e-test/workspace
Artifacts: ~/mistaber-e2e-test/artifacts
tmux session: mistaber-e2e

Ready to begin simulation!
═══════════════════════════════════════════════════════════════
```

### Error Handling During Setup

| Error | Detection | Action |
|-------|-----------|--------|
| Missing system tool | Command not found | Print install instructions, exit 1 |
| Clone fails | git exit code non-zero | Check network, retry, or exit |
| pip install fails | Exit code non-zero | Show error log, suggest fixes |
| npm install fails | Exit code non-zero | Clear cache, retry, or exit |
| Port already in use | Service won't start | Kill existing process or use alternate port |
| MCP unreachable | Connection timeout | Warn (may work later), continue |
| Plugin invalid | Validation fails | Show errors, exit |

---

## Full Encoding Cycle

### Phase 1: Session Initialization

| Step | Action | Expected Outcome | Validation |
|------|--------|------------------|------------|
| 1.1 | Launch Claude CLI with mistaber-skills plugin | Plugin loads, MCP connects, welcome displayed | Screenshot, check loaded plugins |
| 1.2 | Invoke `/using-mistaber` skill | Workflow overview displayed, session file created | File exists with initial state |

### Phase 2: Corpus Preparation

| Step | Action | Expected Outcome | Validation |
|------|--------|------------------|------------|
| 2.1 | Request Sefaria fetch for YD 89 | MCP retrieves Mechaber, Rema, commentaries | Hebrew text files created, MCP calls logged |
| 2.2 | Invoke `/corpus-prep YD 89` | Analysis identifies entities, predicates, machloket | Analysis markdown created with all categories |

**Expected Analysis Content:**
- Entities: meat, dairy, fowl, hard_cheese, time periods
- Predicates: ate(), wants_to_eat(), must_wait(), permits(), prohibits()
- Machloket: Wait time (6h vs 1h), hard cheese rules, fowl status

### Phase 3: HLL Encoding

| Step | Action | Expected Outcome | Validation |
|------|--------|------------------|------------|
| 3.1 | Invoke `/hll-encode` | ASP files generated (facts, rules, worlds) | Files created, encoding guard passes |
| 3.2 | Request syntax validation | Mistaber compiler checks all files | Exit code 0, no errors |

**Expected Encoding Content:**
- Facts file: Entity definitions, time periods
- Rules file: Wait requirements per world, dairy-to-meat rules, exceptions
- Worlds file: 7-world hierarchy with inheritance

### Phase 4: Test Creation and Validation

| Step | Action | Expected Outcome | Validation |
|------|--------|------------------|------------|
| 4.1 | Invoke `/validate --generate-tests` | Test suite YAML created | File with 4 test categories |
| 4.2 | Run tests via CLI | All tests execute and pass | 100% pass rate, results JSON saved |

**Expected Test Categories:**
- Positive tests: Main rules work (Mechaber 6h, Rema 1h)
- Negative tests: Exceptions work (dairy-to-meat no wait)
- Inheritance tests: World hierarchy correct
- Edge cases: Hard cheese, fowl

### Phase 5: Dashboard Validation (Browser)

**CRITICAL: ALL UI components MUST be tested with real browser automation. No shortcuts or early success declarations.**

| Step | Action | Expected Outcome | Validation |
|------|--------|------------------|------------|
| 5.1 | Open dashboard, load YD 89 | Dashboard shows correct reference | Screenshot, header breadcrumb |
| 5.2 | **SourcesView** - Hebrew text | RTL text displays correctly | Hebrew readable, no tofu, proper alignment |
| 5.3 | **QueryView** - Browse ontology | All predicates listed (72+) | All tabs work (Predicates, Functions, Constants, Types) |
| 5.4 | **QueryView** - Run query | Query returns expected results | Results table, bound variables shown |
| 5.5 | **TestsView** - View tests | Test list with categories | Positive tests, Inheritance tests visible |
| 5.6 | **TestsView** - Run All | All tests run with live progress | PASS badges, screenshot |
| 5.7 | **TestsView** - Inspect derivation | Tree renders for selected test | ReactFlow canvas, node colors |
| 5.8 | **WorldsView** - View hierarchy | Kripke world graph renders | 7 worlds visible, arrows show inheritance |
| 5.9 | **WorldsView** - Select world | World details panel opens | Parent/children shown, assertion counts |
| 5.10 | **WorldsView** - Compare worlds | Diff shows Mechaber vs Rema differences | Graph renders, diff colors |
| 5.11 | **CoverageView** - View metrics | Coverage percentage displayed | Progress bars, world coverage breakdown |
| 5.12 | **CoverageView** - Select world | World coverage details shown | Direct assertions vs overrides |
| 5.13 | **ChecklistView** - View checklist | Checklist categories displayed | Halachic, Technical, Coverage, Quality |
| 5.14 | **ChecklistView** - Complete items | Items can be checked | Progress updates in real-time |

**Dashboard Views (6 total):**
- Sources, Query, Tests, Worlds, Checklist, Coverage

**Utilities (2 total):**
- Files, Session

### Phase 6: Quality Review

| Step | Action | Expected Outcome | Validation |
|------|--------|------------------|------------|
| 6.1 | Invoke `/review` skill | Review checklist presented | All categories shown |
| 6.2 | Dashboard ChecklistView | Complete all items with evidence | Progress reaches 100% |
| 6.3 | Approve session | Session marked approved | Status badge green |

**Checklist Categories:**
- Halachic Accuracy (4 items)
- Technical Correctness (4 items)
- Test Coverage (4 items)
- Quality Standards (3 items)

### Phase 7: Commit and Finalize

| Step | Action | Expected Outcome | Validation |
|------|--------|------------------|------------|
| 7.1 | Invoke `/commit` skill | Git commit with structured message | Commit created, files included |
| 7.2 | Export all reports | PDF, JSON, YAML exports | Files in artifacts folder |
| 7.3 | Generate simulation report | Final report.md compiled | Complete summary with timings |

---

## Artifacts & Evidence

### Directory Structure

```
~/mistaber-e2e-test/
├── workspace/                    # Claude's working directory
│   ├── .mcp.json                # Sefaria MCP config
│   ├── .mistaber-session.yaml   # Workflow state tracking
│   └── encoding/
│       ├── sources/             # Fetched Sefaria texts
│       ├── corpus/              # Analysis documents
│       ├── asp/                 # Generated ASP files
│       └── tests/               # Test suite and results
│
├── artifacts/                    # Simulation outputs
│   ├── screenshots/             # 20 numbered PNGs
│   ├── logs/                    # All log files
│   ├── exports/                 # Dashboard exports
│   └── report.md                # Final summary
│
└── scripts/                      # Automation scripts
```

### Screenshot Manifest

| # | Filename | Captures |
|---|----------|----------|
| 01 | dashboard-home.png | Dashboard initial load |
| 02 | sources-hebrew.png | SourcesView - RTL Hebrew text display |
| 03 | query-ontology.png | QueryView - Ontology browser with 72+ predicates |
| 04 | query-tabs.png | QueryView - All tabs (Predicates, Functions, Constants, Types) |
| 05 | tests-list.png | TestsView - Test list with categories |
| 06 | tests-running.png | TestsView - Tests with RUNNING badges |
| 07 | tests-complete.png | TestsView - All tests PASS |
| 08 | derivation-tree.png | TestsView - ReactFlow derivation tree |
| 09 | worlds-hierarchy.png | WorldsView - 7-node Kripke hierarchy |
| 10 | worlds-detail.png | WorldsView - World selection with details panel |
| 11 | worlds-compare.png | WorldsView - Mechaber vs Rema comparison |
| 12 | coverage-overview.png | CoverageView - Coverage percentage and breakdown |
| 13 | coverage-world.png | CoverageView - World-specific coverage details |
| 14 | checklist-view.png | ChecklistView - Checklist categories |
| 15 | checklist-progress.png | ChecklistView - Items being checked |
| 16 | checklist-complete.png | ChecklistView - 100% completion |
| 17 | session-approved.png | Session approved badge |
| 18 | commit-complete.png | Git commit confirmation |

**Note:** All 6 dashboard views MUST have at least one screenshot as evidence.

### Log Files

| File | Contents |
|------|----------|
| conversation.log | Full Claude CLI transcript (prompts + responses) |
| sefaria-calls.log | MCP tool invocations with timestamps |
| api-requests.log | Dashboard backend API calls |
| compile-output.log | Mistaber compiler output |
| test-output.log | Test runner results |

### Export Files

| File | Format | Source |
|------|--------|--------|
| test-results.pdf | PDF | Dashboard TestsView export |
| session.json | JSON | Dashboard SessionView export |
| coverage.yaml | YAML | Dashboard CoverageView export |
| encoding-bundle.zip | ZIP | All ASP files bundled |

---

## Success Criteria

### All Must Pass

| Category | Criterion | How Verified |
|----------|-----------|--------------|
| **Prerequisites** | Python 3.11+ available | `python3 --version` |
| **Prerequisites** | Node.js 20+ available | `node --version` |
| **Prerequisites** | npm available | `npm --version` |
| **Prerequisites** | git available | `git --version` |
| **Prerequisites** | tmux available | `tmux -V` |
| **Prerequisites** | Claude CLI available | `claude --version` |
| **Repository** | Mistaber repo cloned/found | Directory structure valid |
| **Python Env** | Venv created and activated | `which python` points to venv |
| **Python Env** | Mistaber engine installed | `mistaber --version` succeeds |
| **Python Env** | Clingo solver installed | `clingo --version` succeeds |
| **Python Env** | PyYAML installed | `python -c "import yaml"` succeeds |
| **Node Env** | npm dependencies installed | `node_modules/` exists |
| **Node Env** | Frontend builds | `npm run build` succeeds |
| **Services** | Dashboard backend responds | HTTP 200 on /health |
| **Services** | Dashboard frontend loads | HTTP 200 on localhost:5173 |
| **Plugin** | Plugin installed via marketplace | `claude plugin list` shows enabled |
| **Plugin** | All 6 skills discovered | Skill list in Claude session |
| **Plugin** | encoding-orchestrator agent available | Agent appears in Task tool options |
| **MCP** | Sefaria MCP reachable | Connection to SSE endpoint |
| **MCP** | MCP tools available | Tool list includes sefaria functions |
| **Encoding** | Source texts retrieved | Files exist with Hebrew content |
| **Encoding** | Corpus analysis complete | Analysis markdown has all sections |
| **Encoding** | ASP files generated | 3 .lp files in asp/ folder |
| **Encoding** | Syntax validation passes | Compiler exit code 0 |
| **Testing** | Test suite generated | YAML with 4 categories |
| **Testing** | All tests pass | 100% pass rate |
| **Dashboard** | All 6 views load | No console errors |
| **Dashboard** | Hebrew renders correctly | No tofu/boxes |
| **Dashboard** | Derivation tree renders | ReactFlow canvas visible |
| **Dashboard** | World diff works | Comparison shows differences |
| **Dashboard** | Exports generate | PDF/JSON/YAML files created |
| **Review** | Checklist 100% complete | All items checked |
| **Review** | Session approved | Status = "approved" |
| **Commit** | Git commit created | Commit hash returned |

### Failure Handling

| Failure Type | Detection | Recovery Action |
|--------------|-----------|-----------------|
| MCP connection fails | Timeout on Sefaria call | Retry 3x, log error, continue with cached data if available |
| Plugin doesn't load | Missing in claude output | Reinstall via marketplace, verify with `claude plugin list` |
| ASP syntax error | Non-zero compiler exit | Log error, pause for manual fix |
| Test failure | Pass rate < 100% | Log failing tests, continue to capture evidence |
| Dashboard won't load | HTTP error or timeout | Check services running, restart if needed |
| Browser automation fails | CDP error | Retry navigation, fallback to API-only validation |
| Session approval blocked | Progress < 100% | Complete missing checklist items |
| Git commit fails | Pre-commit hook rejects | Fix issues, retry commit |

### Timeout Configuration

| Operation | Timeout | Rationale |
|-----------|---------|-----------|
| Claude prompt response | 5 minutes | Complex skills may take time |
| Sefaria MCP call | 30 seconds | Network latency |
| Test suite execution | 2 minutes | Multiple test cases |
| Browser page load | 30 seconds | Initial bundle load |
| PDF export generation | 1 minute | Complex rendering |
| Git commit | 30 seconds | Hook execution |

---

## Execution Sequence

### tmux Session Layout

```
┌─────────────────────────────────────────────────────────────────┐
│ tmux session: mistaber-e2e                                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Window 0: Services                                              │
│  ┌─────────────────────┬─────────────────────┐                  │
│  │ Pane 0              │ Pane 1              │                  │
│  │ Backend (FastAPI)   │ Frontend (Vite)     │                  │
│  │ Port 8000           │ Port 5173           │                  │
│  └─────────────────────┴─────────────────────┘                  │
│                                                                  │
│  Window 1: Claude                                                │
│  ┌───────────────────────────────────────────┐                  │
│  │ Pane 0                                    │                  │
│  │ Claude CLI (interactive session)          │                  │
│  │ Working dir: ~/mistaber-e2e-test/workspace│                  │
│  └───────────────────────────────────────────┘                  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Timeline

| Time (est.) | Phase | Actions |
|-------------|-------|---------|
| 0:00 - 0:02 | Prerequisites | Check/install system tools (Python, Node, git, tmux, Claude CLI) |
| 0:02 - 0:05 | Repository | Clone repo (or use existing with --skip-clone) |
| 0:05 - 0:10 | Python Env | Create venv, install mistaber, clingo, PyYAML |
| 0:10 - 0:13 | Node Env | npm install dashboard frontend |
| 0:13 - 0:15 | Workspace | Create directories, configure MCP, symlink plugin |
| 0:15 - 0:17 | Services | Launch backend and frontend in tmux |
| 0:17 - 0:20 | Health Check | Verify all systems operational |
| 0:20 - 0:22 | Claude Init | Start Claude CLI, verify plugin loaded |
| 0:22 - 0:25 | Workflow | Run /using-mistaber, initialize session |
| 0:25 - 0:30 | Source Fetch | Sefaria MCP calls, save Hebrew texts |
| 0:30 - 0:35 | Corpus Prep | Run /corpus-prep, generate analysis |
| 0:35 - 0:45 | Encoding | Run /hll-encode, generate ASP files |
| 0:45 - 0:47 | Syntax Check | Compile and validate ASP |
| 0:47 - 0:52 | Test Gen | Run /validate --generate-tests |
| 0:52 - 0:55 | Test Run | Execute test suite via CLI |
| 0:55 - 1:10 | Dashboard | Browser validation of all 8 views |
| 1:10 - 1:15 | Review | Run /review, complete checklist |
| 1:15 - 1:18 | Approval | Approve session in dashboard |
| 1:18 - 1:20 | Commit | Run /commit, export reports |
| 1:20 - 1:22 | Report | Generate final simulation report |

**Total Estimated Duration: ~80-85 minutes**

Note: First run with `--skip-clone` will be faster (~70 minutes) since repo already exists.

---

## Implementation Notes

- All code will be written during implementation phase
- Debug issues as they arise
- Adjust timeouts and retries based on actual behavior
- Document any deviations from this design in the final report

### External Service Handling

**CRITICAL:** External service outages (e.g., Sefaria MCP) are NOT excuses to stop testing early.

| Scenario | Action |
|----------|--------|
| Sefaria MCP down | Log error, continue testing all OTHER components (dashboard views, plugin skills, etc.) |
| Partial data retrieved | Use what's available, document gaps |
| Complete failure | Test with mock/cached data if available |

**The E2E simulation tests OUR infrastructure. External service issues should be noted but NEVER used as reason to declare incomplete work as "success".**

### Plugin Installation (SOLVED)

The correct plugin installation method is:

```bash
# Add local marketplace
claude plugin marketplace add /path/to/repo/marketplace

# Install plugin from marketplace
claude plugin install mistaber-skills@mistaber-marketplace

# Verify installation
claude plugin list
# Should show: mistaber-skills@mistaber-marketplace ✔ enabled (user scope)
```

**DO NOT use:**
- `--plugin-dir` flag (only validates, does NOT load skills)
- Symlinks to `.claude/` directory
- Manual plugin copying
