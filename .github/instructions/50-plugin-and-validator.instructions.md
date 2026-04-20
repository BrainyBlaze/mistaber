---
applyTo: "marketplace/plugins/**"
---

# Mistaber — plugin / agent skill / MCP server PR review

Applies to `marketplace/plugins/mistaber-skills/**`. Layers on top of `00-base.instructions.md`.

The plugin defines the **agent's supervised contract**: phase skills, guard hooks, validator subagent, MCP server wrappers, and slash commands. Changes here must preserve the hard-gate semantics that prevent an agent from bypassing human supervision.

## 1. Hook registration `[CRITICAL]`

`marketplace/plugins/mistaber-skills/hooks/hooks.json` wires every guard hook to a Claude Code event. Every script in `marketplace/plugins/mistaber-skills/hooks/scripts/` must have a matching registration. A new guard script without a registration line: `[CRITICAL]` — the hook won't fire.

Conversely, a registration pointing at a non-existent script: `[CRITICAL]`.

## 2. Validator subagent contract `[CRITICAL]`

`marketplace/plugins/mistaber-skills/agents/encoding-validator.md` is the read-only gate every phase transition goes through. Changes must preserve:

- The five `### phase=<name>` sections and their "Required items" lists. Removing an item relaxes the gate: `[CRITICAL]` — `validator-gate.py` hook relies on these to decide whether `validation-report-<phase>.md` is complete.
- The validator is **read-only**. A diff that gives the validator mutation capabilities (Write, Edit, mutating MCP tools): `[CRITICAL]` — it must never fix things itself; it only reports.
- The output contract (JSON frontmatter with `passed: true|false`, `findings_summary`, `phase`, `session_id`). Changing schema without coordinating `validator-gate.py`: `[CRITICAL]`.

## 3. Phase skill invariants `[CRITICAL]` for the hard-gate items, `[IMPORTANT]` for the rest

For each of `skills/corpus-prep/`, `skills/hll-encode/`, `skills/validate/`, `skills/review/`, `skills/commit/SKILL.md`:

- The "MANDATORY" dashboard-state calls (`mcp__mistaber__session_update_checkpoint`, `mcp__mistaber__session_add_note`, `mcp__mistaber__session_log_source_fetch`, etc.) that CLAUDE.md also codifies: weakening these is `[CRITICAL]`.
- The pre-transition "invoke `encoding-validator` subagent" step: removing it is `[CRITICAL]`.
- The Definition of Done checklists at the end of each SKILL.md: weakening is `[IMPORTANT]`.
- Skill frontmatter (`name:`, `description:`): must stay coherent so Claude Code's skill dispatcher routes correctly. Garbled descriptions that break dispatch: `[CRITICAL]`.

## 4. Guard-hook semantics `[CRITICAL]`

Each guard script in `marketplace/plugins/mistaber-skills/hooks/scripts/` has a specific invariant it enforces. Changes must preserve:

- `ontology-guard.py` — blocks Write/Edit to `mistaber/ontology/**`. Weakening / widening the allowlist: `[CRITICAL]`.
- `clingo-guard.py` — blocks `import clingo`, `subprocess.*clingo`, raw clingo-python bindings. Weakening: `[CRITICAL]`.
- `sefaria-guard.py` — blocks `WebFetch` + direct HTTP to sefaria.org. Weakening: `[CRITICAL]`.
- `phase-gate.py` — blocks Write to seif files without the relevant checkpoint approved. Weakening: `[CRITICAL]`.
- `validator-gate.py` — blocks `session_update_checkpoint(status='pending_review')` without a `passed: true` validation report. Weakening: `[CRITICAL]`.
- `git-commit-guard.py` — blocks `git commit` of ontology files without `review` approved, and blocks `git push` to main/master. Weakening either: `[CRITICAL]`.
- `command-sandbox.py` — blocks `git push --force`, `git reset --hard`, `git clean -f`, broad `rm -rf`, `chmod 777`, `curl | sh`. Weakening: `[CRITICAL]`.
- `path-validator.py` — enforces worktree sandboxing. A diff that allows arbitrary-path writes: `[CRITICAL]`.

For each guard, the test in `marketplace/plugins/mistaber-skills/tests/test_<guard>.py` (where present) must continue to pass. New guard logic without a test: `[IMPORTANT]`.

## 5. MCP server `mcp_mistaber.py` `[IMPORTANT]`, `[CRITICAL]` when noted

`marketplace/plugins/mistaber-skills/servers/mcp_mistaber.py`:

- Adds a new `@mcp.tool()`: must have a docstring. Missing: `[IMPORTANT]`.
- Tool-level side effects (mutations) must go through `mistaber_client.*` which does its own auth + error handling. Direct HTTP / DB calls from the MCP tool: `[IMPORTANT]`.
- The `_run_cli` helper's subprocess invocation must stay bounded by `timeout` — unbounded subprocesses block agent progress: `[IMPORTANT]`.
- New tools that mutate state (checkpoint transitions, notes, source-fetches) must return the structured dict shape defined by the existing wrappers — the agent parses these. Schema drift: `[CRITICAL]`.
- Removing or renaming an existing tool: `[CRITICAL]` unless the skill files are updated in the same PR to use the new name.

## 6. Slash commands (`commands/*.md`) `[IMPORTANT]`

- `/mistaber-review-copilot` specifically: the state file path must stay relative to `$WORKTREE_PATH` and never absolute. Any diff that hardcodes `/tmp/` or `/app/` paths: `[CRITICAL]`.
- Argument handling: must validate the PR number argument is numeric before use in `gh` commands (shell-injection surface).
- The Copilot-comment filter (`copilot[bot]`, `github-advanced-security[bot]`): do not expand without justification — broadening creates noise.

## 7. `mistaber_client.py` `[IMPORTANT]`

`marketplace/plugins/mistaber-skills/lib/mistaber_client.py`:

- The STRICT-mode toggle (`MISTABER_CLIENT_STRICT`) must remain opt-in, defaulted to off. A diff flipping the default: `[CRITICAL]` — breaks agent resilience when the API is briefly unreachable.
- Adding a new API wrapper: must accept optional `api_key_override` in the same style as existing wrappers, for testability.
- Error types raised (`MistaberClientError` and subclasses) are part of the agent contract — do not replace with bare `Exception`.

## 8. Test coverage for plugin changes `[IMPORTANT]`

- New hook script without a `tests/test_<hook>.py`: `[IMPORTANT]`.
- New MCP tool without a `tests/test_mcp_<tool_area>.py` case: `[IMPORTANT]`.
- Validator subagent behaviour changes (`agents/encoding-validator.md`): no direct test — flag `[IMPORTANT]` if the change could regress a hard-gate.

## 9. What NOT to flag (in addition to 00-base)

- Cosmetic reflow of the long SKILL.md narratives — they're human-facing docs.
- Hebrew/Russian terminology inside skill descriptions.
- The verbose error messages in guard scripts — they're intentionally instructive for agents.
