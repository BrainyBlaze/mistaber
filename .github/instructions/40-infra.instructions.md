---
applyTo: "docker/**,scripts/**,.github/workflows/**,docker-compose.yml,Dockerfile*,tests/shell/**"
---

# Mistaber — infrastructure (Docker / shell / CI) PR review

Applies to containers, shell scripts, CI workflows, and their tests. Layers on top of `00-base.instructions.md`.

## 1. Shell safety preamble `[CRITICAL]`

Every shell script in `scripts/**` and every `bash -c` / heredoc body in `.github/workflows/**.yml` that runs on the deploy host or inside the container must start with `set -euo pipefail` (or equivalent `set -eu` + explicit pipefail handling).

A new shell script lacking this preamble is `[CRITICAL]` — it will silently continue on first-command failure and drop the exit code of pipelines.

Exception: interactive helper scripts clearly intended for manual `source`ing may opt out with a `# shellcheck disable=...` comment and an explanation.

## 2. Silent error swallowing `[IMPORTANT]`

Patterns like `| true`, `2>/dev/null`, `|| :` are acceptable ONLY when:
- The line has a preceding or inline comment explaining **why** the failure is expected, OR
- The failure mode is documented in a nearby block comment.

An uncommented `2>/dev/null || true` on a critical-path step (fetch, push, health check, DB migration) is `[IMPORTANT]` with remediation: `Either remove the silencer so real failures abort, or add a comment justifying why this failure is acceptable.`

## 3. Entrypoint invariants `[CRITICAL]`

`docker/entrypoint.sh` is load-bearing for every container boot. Changes must preserve:

- The numbered section comments (`# 1. Set git identity`, `# 2. Authenticate GitHub…`, …). A diff that reorders sections without renumbering / updating comments: `[IMPORTANT]`.
- The `restore_worktrees` function's fatal-on-fetch-failure behaviour (`git fetch --prune origin` must still abort on failure). A diff that adds `|| true` to the fetch: `[CRITICAL]`.
- The `flock` on `$app_dir/.worktrees/.locks/startup.lock` that wraps restoration. Removing the flock: `[CRITICAL]`.
- The pre-fetch `git worktree prune` that cleans orphan admin entries. Removing: `[IMPORTANT]` — production will regain the noisy "fatal: not a git repository: /app/.git/worktrees/<name>" spam on every boot.
- The `.mcp.json` refresh loop that overwrites worktree copies with `/app/.mcp.json` AFTER restoration. Removing: `[CRITICAL]` — older session branches will see stale manifests and their agent claude processes will fail to register `mistaber` MCP.
- The `.mcp.json` absolute-path rewrite. Removing: `[CRITICAL]` — older session branches don't have the MCP server file at the relative path.
- The `CLAUDE_CODE_OAUTH_TOKEN` export path. Any diff that reintroduces `claude setup-token "$CLAUDE_TOKEN"` on the main path (rather than as a last-resort fallback) is `[CRITICAL]` — that command requires a TTY and fails under `docker compose exec`.
- The Claude Code onboarding bypass block (writes `hasCompletedOnboarding`, `bypassPermissionsModeAccepted`, `hasTrustDialogAccepted`, plus the `/app` project trust entry to `.claude.json`). Removing: `[CRITICAL]` — every agent session terminal will stall on the theme picker.

## 4. Drain script `[CRITICAL]`

`scripts/drain-session-branches.sh`:
- Must use `git push origin <branch> --force` for the drain push — NOT `--force-with-lease`. See the script's docstring for why (unicode branch names, stale lease info). A diff changing this without testing evidence: `[CRITICAL]`.
- Default `BACKUP_DIR` must be container-writable (under `$REPO/.worktrees/.drain-backups/<ts>/`) — host paths like `/opt/mistaber/drain-backups` won't work inside the container. `[CRITICAL]` if reverted.
- Exit 1 on any branch's final failure. `[CRITICAL]` if the exit-1 path is neutered.

## 5. Deploy workflow ordering `[CRITICAL]`

`.github/workflows/deploy.yml`:
- The "Pull latest code on server" step must run **before** the "Pre-deploy drain" step. The drain script is copied from the server's `/opt/mistaber/scripts/` which only exists after the pull. Reversing the order: `[CRITICAL]`.
- Path-trigger filter under `on.push.paths` must include `scripts/**`. Drain-script changes need a deploy to propagate. `[IMPORTANT]` if `scripts/**` is removed.
- Health-check step must **poll** until `/health` returns 2xx with a deadline, not a fixed sleep. A diff reverting to `sleep 15; curl` without a loop: `[CRITICAL]` — backend entrypoint can take 30-90s.
- Secrets (`DATABASE_URL`, `JWT_SECRET_KEY`, `CLAUDE_TOKEN`, etc.) must come from `secrets.*` context, never hardcoded in the workflow body. `[CRITICAL]` if any secret is inlined.

## 6. `docker-compose.yml` `[IMPORTANT]`, `[CRITICAL]` when noted

- New env var passthroughs (under `environment:`) should follow the `- KEY` (host-env forward) or `- KEY=${HOST_KEY}` (mapping) pattern consistently. Mixed patterns without justification: `[NIT]`.
- Volume changes (`worktrees:`, `claude-creds:`) are load-bearing. A diff that makes either non-persistent (e.g. removes from `volumes:` section, changes to `tmpfs`) without an explicit migration plan: `[CRITICAL]`.
- Port exposure changes on `frontend` (currently `3000:80`): `[IMPORTANT]` — external DNS (`ide.mistaber.ai`) is pointed here.
- Adding a new service without `restart: unless-stopped`: `[IMPORTANT]`.
- Removing `CLAUDE_CODE_OAUTH_TOKEN=${CLAUDE_TOKEN}` from the backend environment: `[CRITICAL]` — agent sessions will lose auth.

## 7. Dockerfile hygiene `[IMPORTANT]`

`Dockerfile.backend`:
- Layer caching: instruction order should minimize rebuild surface. `COPY . .` early (before `pip install`) that isn't justified by a multi-stage build: `[IMPORTANT]`.
- No hardcoded secrets / tokens in any `RUN`, `ENV`, or `ARG` default value.
- `WORKDIR /app` must match the entrypoint's assumed paths. Changing it without audit: `[CRITICAL]`.
- Adding system packages via `apt-get`: should use `apt-get update && apt-get install -y --no-install-recommends ...` and `rm -rf /var/lib/apt/lists/*` in the same layer. `[IMPORTANT]` if not.

## 8. Shell tests `[IMPORTANT]`

Every non-trivial change to `docker/entrypoint.sh` or `scripts/*.sh` should have a corresponding `tests/shell/test_*.sh` exercising the change — either updating an existing test or adding a new one.

Existing shell tests:
- `tests/shell/test_drain_retry.sh` — drain retry + tar-on-fail
- `tests/shell/test_entrypoint_flock_fetch.sh` — flock + fatal fetch

New functionality in entrypoint (e.g. `.mcp.json` rewrite, worktree admin reconstruction) — `[IMPORTANT]` to request a shell test if the PR doesn't add one.

## 9. Path-filter hygiene in `deploy.yml` `[IMPORTANT]`

The `on.push.paths` list is the safety valve that keeps infra-only PRs from deploying. When a new critical runtime file is introduced (e.g. a new `scripts/*.sh` the entrypoint invokes, a new `docker/*.sh` helper), it must be added to `paths`. Missing: `[IMPORTANT]` — fix lands on main but never deploys.

Conversely: including paths that have no runtime impact (`docs/**`, `**/*.md` unless referenced by scripts) just creates spurious deploys — `[NIT]`.

## 10. YAML syntax `[CRITICAL]`

Every `.yml` / `.yaml` file in the diff must parse. If CI's own YAML can't parse, the workflow silently won't trigger.

A change to `.github/workflows/*.yml` that breaks `python -c "import yaml; yaml.safe_load(open(...))"`: `[CRITICAL]`.

## 11. What NOT to flag (in addition to 00-base)

- Comments in shell scripts about historic bugs (they're load-bearing documentation; preserve them).
- Existing `claude-creds` and `worktrees` volume names — renaming them is an explicit migration, not a style choice.
- The `# 1.` / `# 2.` section numbering in `entrypoint.sh` if the sections themselves are unchanged.
- The verbose docstring of `scripts/drain-session-branches.sh` — it intentionally documents the five independent fixes its history carries.
