# Mistaber MCP server — tool reference

The `mistaber` MCP server (`marketplace/plugins/mistaber-skills/servers/mcp_mistaber.py`)
runs as a stdio-mode FastMCP process spawned by Claude Code. It exposes two
families of tools:

1. **Session state wrappers** — thin pass-throughs to the dashboard's REST
   session-state API (`lib/mistaber_client.py`). These mutate dashboard state
   (checkpoint transitions, notes, source-fetch logs, metrics). Each returns
   a JSON object; all mutating endpoints return at minimum `{"ok": bool}`.
2. **Engine CLI wrappers** — subprocess invocations of the `mistaber` CLI
   against the current worktree's `mistaber/ontology/` directory. Used for
   solver queries, scenario analysis, derivation traces.

## Environment

The server reads these environment variables at startup:

| Variable | Default | Effect |
|----------|---------|--------|
| `MISTABER_API_BASE` | `http://localhost:8000` | Dashboard base URL |
| `MISTABER_API_KEY`  | (unset) | API key for `X-API-Key` header |
| `MISTABER_SESSION_ID` | (unset) | Session the agent is operating in |
| `WORKTREE_PATH`    | (unset) | Absolute path to the session worktree; used to resolve `mistaber/ontology/` for engine calls |

Without session credentials, mutating tools will fail with a clear error
rather than silently no-op.

## Session-state tools

| Tool | Purpose |
|------|---------|
| `session_get_state`          | Returns the full dashboard-tracked session state (checkpoints, notes, metrics, source chain). |
| `session_get_checkpoint`     | Returns one checkpoint by name (`corpus-prep | hll-encode | validate | review | commit`). |
| `session_update_phase`       | Updates `session.phase`. |
| `session_update_checkpoint`  | Transitions a checkpoint's status and attaches artifacts / metadata. Hard-gated by the validator — see `hooks/scripts/validator-gate.py`. |
| `session_log_source_fetch`   | Appends a Sefaria source reference to the source chain. |
| `session_add_note`           | Adds a phase-scoped note. |
| `session_update_metrics`     | Merge-updates the session metrics dict (rules, worlds, test counts). |
| `session_update_complexity`  | Updates `complexity.score` + optional factor breakdown. |
| `session_update_dependencies` | Records required/affects-this-seif dependencies. |
| `session_update_questions`   | Updates the open-question ledger. |

All mutating calls are thin wrappers around `mistaber_client.*` — they do not
implement auth or retry themselves; the client library handles that.

## Engine tools (local subprocess)

| Tool | Purpose |
|------|---------|
| `engine_query`     | Pattern match against the loaded ontology atoms (`mistaber query`). |
| `engine_analyze`   | Inject scenario facts, solve against a specified world, return atoms (`mistaber analyze`). |
| `engine_machloket` | Compare a pattern across worlds to surface disputes (`mistaber machloket`). |
| `engine_explain`   | Return the xclingo derivation tree for an atom (`mistaber explain`). |
| `engine_compare`   | Run the same query against multiple worlds (`mistaber compare`). |
| `engine_health`    | Subprocess health check — verifies the `mistaber` CLI is on `PATH` and the ontology directory resolves. |
| `dsl_build`        | Runs `python -m mistaber.dsl.build` in the worktree. Mutating — recompiles `dsl/**.hll` into `ontology/**.lp`. |

All engine tools read the ontology from `${WORKTREE_PATH}/mistaber/ontology`,
falling back to `./mistaber/ontology` when `WORKTREE_PATH` is unset.

## Error handling

All tools return a JSON object. Failures surface as `{"ok": false, "error":
"<sanitised>", "hint": "<actionable next step>"}`. Subprocess stderr from
engine tools is trimmed to 500 characters and absolute paths to `/home/<user>/`
or `/root/` are collapsed to `~/` before being returned — this avoids leaking
the caller's local filesystem layout.

## Adding a new tool

1. Add the implementation as an `@mcp.tool()` function with a clear docstring.
2. For mutating tools, route through `lib/mistaber_client.py` (never raw
   HTTP from the MCP module).
3. Add a test under `marketplace/plugins/mistaber-skills/tests/`.
4. If the tool changes validator semantics, update the relevant
   `phase=<name>` section in `agents/encoding-validator.md`.

See `.github/instructions/50-plugin-and-validator.instructions.md` §5 for the
review rules that apply to MCP server changes.
