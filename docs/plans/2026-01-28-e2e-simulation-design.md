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

The setup script must:

1. **Create directory structure**
   - `~/mistaber-e2e-test/workspace/` - Claude's working directory
   - `~/mistaber-e2e-test/artifacts/` - Screenshots, logs, exports
   - `~/mistaber-e2e-test/scripts/` - Automation scripts

2. **Set up Python environment**
   - Create venv in workspace
   - Install mistaber engine from source (`/home/dev/prj/hsrs`)
   - Install PyYAML for plugin hooks

3. **Configure MCP servers**
   - Create `.mcp.json` with Sefaria SSE endpoint
   - Verify MCP connection works

4. **Install mistaber-skills plugin**
   - Symlink plugin to `.claude/` in workspace
   - Validate plugin structure

5. **Install dashboard dependencies**
   - Backend: pip install in dashboard directory
   - Frontend: npm install

6. **Launch services in tmux**
   - Backend on port 8000
   - Frontend on port 5173
   - Health check both before proceeding

---

## Full Encoding Cycle

### Phase 1: Session Initialization

| Step | Action | Expected Outcome | Validation |
|------|--------|------------------|------------|
| 1.1 | Launch Claude CLI with mistaber-skills plugin | Plugin loads, MCP connects, welcome displayed | Screenshot, check loaded plugins |
| 1.2 | Invoke `/workflow-guide` skill | Workflow overview displayed, session file created | File exists with initial state |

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

| Step | Action | Expected Outcome | Validation |
|------|--------|------------------|------------|
| 5.1 | Open dashboard, load YD 89 | Dashboard shows correct reference | Screenshot, header breadcrumb |
| 5.2 | TestsView - Run All | All tests run with live progress | PASS badges, screenshot |
| 5.3 | TestsView - Inspect derivation | Tree renders for selected test | ReactFlow canvas, node colors |
| 5.4 | SourcesView - Hebrew text | RTL text displays correctly | Hebrew readable, no tofu |
| 5.5 | QueryView - Run query | Query returns expected results | Results table, copy works |
| 5.6 | WorldsView - Compare worlds | Diff shows Mechaber vs Rema differences | Graph renders, diff colors |
| 5.7 | CoverageView - Export PDF | PDF generated with real metrics | File saved, contents verified |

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
| 01 | session-start.png | Claude CLI with plugin loaded |
| 02 | workflow-init.png | Workflow guide skill output |
| 03 | source-fetch.png | Sefaria MCP response with Hebrew |
| 04 | corpus-prep.png | Analysis with entities/predicates |
| 05 | hll-encode.png | Generated ASP file confirmation |
| 06 | test-generation.png | Test suite categories |
| 07 | dashboard-home.png | Dashboard initial load |
| 08 | tests-running.png | Tests with RUNNING badges |
| 09 | tests-complete.png | All tests PASS |
| 10 | derivation-tree.png | ReactFlow tree visualization |
| 11 | sources-hebrew.png | RTL Hebrew text display |
| 12 | query-results.png | Query with bound variables |
| 13 | world-graph.png | 7-node world hierarchy |
| 14 | world-diff.png | Mechaber vs Rema comparison |
| 15 | coverage-metrics.png | Coverage progress bars |
| 16 | review-checklist.png | CLI review skill output |
| 17 | checklist-progress.png | Dashboard checklist in progress |
| 18 | checklist-complete.png | 100% completion |
| 19 | session-approved.png | Green approved badge |
| 20 | commit-complete.png | Git commit confirmation |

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
| **Setup** | Python venv created and activated | `which python` points to venv |
| **Setup** | Mistaber engine installed | `mistaber --version` succeeds |
| **Setup** | Plugin loads without errors | No errors in session start |
| **Setup** | Sefaria MCP connects | MCP tool calls succeed |
| **Setup** | Dashboard backend responds | HTTP 200 on /health |
| **Setup** | Dashboard frontend loads | Page renders in browser |
| **Encoding** | Source texts retrieved | Files exist with Hebrew content |
| **Encoding** | Corpus analysis complete | Analysis markdown has all sections |
| **Encoding** | ASP files generated | 3 .lp files in asp/ folder |
| **Encoding** | Syntax validation passes | Compiler exit code 0 |
| **Testing** | Test suite generated | YAML with 4 categories |
| **Testing** | All tests pass | 100% pass rate |
| **Dashboard** | All 8 views load | No console errors |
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
| MCP connection fails | Timeout on Sefaria call | Retry 3x, then abort with error logged |
| Plugin doesn't load | Missing in claude output | Check symlink, reinstall, retry |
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
| 0:00 - 0:03 | Setup | Create directories, install dependencies, configure MCP |
| 0:03 - 0:05 | Services | Launch backend, frontend, verify health |
| 0:05 - 0:07 | Claude Init | Start Claude CLI, verify plugin loaded |
| 0:07 - 0:10 | Workflow | Run /workflow-guide, initialize session |
| 0:10 - 0:15 | Source Fetch | Sefaria MCP calls, save Hebrew texts |
| 0:15 - 0:20 | Corpus Prep | Run /corpus-prep, generate analysis |
| 0:20 - 0:28 | Encoding | Run /hll-encode, generate ASP files |
| 0:28 - 0:30 | Syntax Check | Compile and validate ASP |
| 0:30 - 0:35 | Test Gen | Run /validate --generate-tests |
| 0:35 - 0:38 | Test Run | Execute test suite via CLI |
| 0:38 - 0:50 | Dashboard | Browser validation of all 8 views |
| 0:50 - 0:55 | Review | Run /review, complete checklist |
| 0:55 - 0:58 | Approval | Approve session in dashboard |
| 0:58 - 1:00 | Commit | Run /commit, export reports |
| 1:00 - 1:02 | Report | Generate final simulation report |

**Total Estimated Duration: ~60-65 minutes**

---

## Implementation Notes

- All code will be written during implementation phase
- Debug issues as they arise
- Adjust timeouts and retries based on actual behavior
- Document any deviations from this design in the final report
