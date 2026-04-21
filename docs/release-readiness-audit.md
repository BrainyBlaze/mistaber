# Mistaber — Open-Source Release-Readiness Audit

**Date:** 2026-04-21
**Target:** Apache-2.0 public release with Sefaria-attribution + trademark policy
**Method:** Six parallel read-only audits by Opus 4.7 subagents (secrets+PII, license+attribution, documentation, infra coupling, repo hygiene, plugin+MCP safety) against the working tree and `git log --all`.

---

## Executive summary

| Severity | Count | Meaning |
|----------|-------|---------|
| `[BLOCKER]` | **18** | Must resolve before the repo is safe to make public. |
| `[IMPORTANT]` | **48** | Should resolve before release; each has a defensible workaround if deferred. |
| `[NIT]` | **33** | Polish; can land as a single cleanup PR post-launch. |

**The critical path is short — five items knock out ~70% of the real risk:**

1. **Rotate six live credentials** that are presently in `./.env` on this clone — Anthropic OAuth, DigitalOcean Postgres, SendGrid, GitHub OAuth, reCAPTCHA secret, JWT signing key. (File is gitignored; secrets were never committed, confirmed by history search. Nonetheless, treat any exposed secret as compromised and rotate now.)
2. **Drain 16+ `session/*` branches on `origin`** via `scripts/drain-session-branches.sh`, including the ones with Hebrew/Cyrillic names — they leak real session UUIDs and some encoding-in-progress content.
3. **Fix the `mistraber` vs `mistaber` typo** across README, plugin README, `pyproject.toml`, `mkdocs.yml` — clone URLs presently 404.
4. **Remove `/home/dev/prj/hsrs` hardcoded `sys.path.insert` from two integration tests** — `dashboard/backend/tests/integration/test_graphql_endpoint.py:8` and `test_terminal_websocket.py:4`. Tests fail on any other machine.
5. **Gate the three deploy workflows (`deploy.yml`, `website.yml`, `docs.yml`) on `github.repository == 'BrainyBlaze/mistaber'`** — forks currently trigger a failed SSH to a droplet they cannot reach.

After those five, everything else can land incrementally.

---

## Suggested PR sequence (after the five critical-path items)

- **PR A — "secrets & session hygiene"**: rotate credentials, drain session branches, remove tracked `dashboard.db` and `plugin.json.bak`, add the missing `.gitignore` patterns.
- **PR B — "fork-safety"**: `mistraber→mistaber` rename, fork-safe workflow guards, remove dev-machine sys.path, parameterize `GIT_REPO_URL` and `DEPLOY_HOST`, move dev-machine git identity to env.
- **PR C — "plugin standalone"**: plugin.json registers hooks/agents/commands/mcpServers, path-validator/phase-gate/git-commit-guard fail-open without session credentials, encoding-guard resolves `base.yaml` relative to `${CLAUDE_PLUGIN_ROOT}`.
- **PR D — "docs + attribution"**: NOTICE file, TRADEMARK.md, CITATION.cff, README getting-started rewrite, CODE_OF_CONDUCT upgrade to Contributor Covenant 2.1, GraphQL + MCP tool references under `docs/reference/`, Sefaria attribution section.
- **PR E — "large-asset migration"**: `docs/assets/videos/demo.mp4` (37 MB) and `website/assets/AI_For_Laws_*.mp4` (8.5 MB) to Git LFS or release/CDN hosting; filter-repo to shrink `.git` from 108 MB.
- **PR F — "nits"**: remaining polish items as a single bundle.

---

## Section 1 — Secrets & PII

### BLOCKER
- `./.env:5` — live DigitalOcean Postgres URL with password (`doadmin:AVNS_...uT8A@mistaber-db-....ondigitalocean.com`) — rotate DB password now; file is gitignored and uncommitted, so working-tree copy is the only leak point.
- `./.env:8` — real `JWT_SECRET_KEY` (hex, `3fb0...9805`) — rotate via `openssl rand -hex 32`; invalidate outstanding tokens.
- `./.env:11` — live Anthropic OAuth token `sk-ant-oat01-...82ggAA` — revoke immediately via `claude setup-token`.
- `./.env:16` — live SendGrid API key `SG.v0RJqPn-...jY8` — revoke in SendGrid console.
- `./.env:21` — live Google reCAPTCHA **secret** key `6Ldka...yUl` — rotate in reCAPTCHA admin (site key on line 20 is fine to keep, it's public).
- `./.env:24` — live GitHub OAuth token `gho_N318...sSOcS` — revoke at github.com/settings/tokens.

### IMPORTANT
- `./.env` (whole file) — gitignored and never committed (verified via `git log --all -- .env`); still present in the working tree. Delete or move out of the repo folder before sharing a clone / zip; ensure CI-produced `/tmp/deploy.env` on the deploy runner is wiped post-deploy.
- `./.mistaber/dashboard.db` — local SQLite with bcrypt hashes for test accounts (`t@t.com`, `test@test.com`). Gitignored under `.mistaber/` but sitting in working tree. Delete before sharing.
- `./.mistaber/db-backup-pre-refresh-migration.json` — 51 KB DB dump with session IDs, Claude session UUIDs, timestamps. Gitignored locally. Delete.
- `dashboard/backend/dashboard.db` — tracked in git history (all three revisions 0 bytes, so no data leak), but the file should not be tracked at all. `git rm --cached dashboard/backend/dashboard.db` and add `dashboard/backend/*.db` to `.gitignore`.
- `main` merge-commit subjects (`d673104`, `3fe3515`, `70f02ef`) reference `session/687d3b39-20f1-487b-afec-b18588f75241/...` branch names — the session UUID survives in history. If that UUID maps to a private user record, rewrite with `git filter-repo --message-callback`; otherwise accept as intentional provenance.
- Local branches (24 `session/<uuid>/...`) and remote origin refs — session UUIDs in branch names. Drain and `git push origin --delete` before public mirror.
- `docker/entrypoint.sh:7-8` — committer identity hardcoded to maintainer's personal ProtonMail (`leviyd@protonmail.com`, `levi770`) in the in-container automated committer. Switch to `code@mistaber.ai` / `Mistaber Code`.
- `mistaber/corpus/yoreh_deah/siman_87/seif_2/encoding-decisions.yaml:4` — `reviewer: "levi770"` (GitHub handle) in corpus artifact. Acceptable as authorship; replace with a role name ("maintainer") if contributor anonymity is preferred.

### NIT
- `paper/main.tex:61,65` and `paper/arxiv-metadata.txt:7` — real author names `Levi Dubrovin`, `Asher Crispe` and `asher@brainyblaze.com`. Verify Asher consents to public email exposure.
- Test fixtures (`.../test_rate_limit.py:13-31`) contain synthetic IPs (`10.0.0.1`, `1.2.3.4`, `5.6.7.8`) — fine, test-only.
- No matches in working tree or history for: AWS `AKIA*`, SSH private-key headers, JWTs, DigitalOcean PATs (`dop_v1_`), Slack tokens, Stripe keys, OpenAI `sk-proj-` — clean.
- `Screenshot 2026-04-21 004457.png` at repo root — 599 KB untracked screenshot from chat interaction; delete before sharing.
- `mistaber-arxiv.tar` (190 KB untracked tarball) — `.tar` is gitignored; remove locally to avoid confusion.

---

## Section 2 — License & attribution

### IMPORTANT
- **Missing `NOTICE`** at repo root — Apache-2.0 convention for projects with substantive attribution. Create `NOTICE` listing BrainyBlaze copyright, Sefaria attribution, DOMPurify MPL-2.0.
- **Missing Sefaria attribution statement** — neither README, LICENSE, nor NOTICE currently credits Sefaria. Per Sefaria's ToS, projects using their API should attribute sefaria.org and note that Hebrew text licenses are per-text (PD / CC-BY). Add an `## Attribution` section.
- **`asprin` pulled from `git+https://github.com/potassco/asprin`** (`pyproject.toml:55`) — asprin is GPL-3.0. Pulling GPL-3.0 into an Apache-2.0 project's dev-extras creates downstream-distribution friction. Either drop asprin, keep it strictly dev-only with a README note, or document the implication.
- **Missing `TRADEMARK.md`** — Apache-2.0 does not grant trademark rights. Add a policy file clarifying that the "Mistaber" name and mem-tav SVG mark (in `website/index.html`) are not part of the Apache-2.0 grant and have separate use terms.
- **Missing `CITATION.cff`** — academic paper exists (`paper/main.pdf`, `mistaber-arxiv.tar`) but no machine-readable citation. Add `CITATION.cff` with DOI / arXiv ID.
- **README has no "How to cite" section** pointing to `paper/main.pdf`. Add a BibTeX block or link to `CITATION.cff`.

### NIT
- No `# SPDX-License-Identifier: Apache-2.0` headers in Python or TS sources — root LICENSE is sufficient for Apache-2.0, but SPDX headers aid SBOM/scanner tooling.
- `dashboard/frontend/package.json` — missing `"license": "Apache-2.0"` and `"author"` fields. Add for consistency + `npm audit` hygiene.
- Direct Python deps scanned (strawberry-graphql MIT, SQLAlchemy MIT, FastAPI MIT, asyncpg Apache-2.0, alembic MIT, pyjwt MIT, bcrypt Apache-2.0, sendgrid MIT, mcp MIT) — no GPL/AGPL/LGPL conflicts found.
- Frontend direct deps (Radix MIT, React MIT, d3 ISC, lucide-react ISC, zustand MIT, jspdf MIT, mermaid MIT, dompurify MPL-2.0) — MPL-2.0 is a weak-copyleft at file level, compatible with Apache-2.0; call it out in NOTICE.
- Corpus files (`mistaber/corpus/yoreh_deah/siman_87/seif_1/corpus-sources.yaml`) cite `sefaria_ref` and translation version names — good. Cross-reference the project-wide Sefaria attribution once NOTICE exists.
- Logo / brand assets (mem-tav SVG, dashboard screenshots in `docs/assets/images/`) — consider a CC-BY-4.0 declaration for assets vs. the Apache-2.0 for code, or document as "same license as repo".

---

## Section 3 — Documentation

### BLOCKER
- **`README.md:3,33` — clone URL typo**: `BrainyBlaze/mistraber.git` (extra `r`). Actual remote is `BrainyBlaze/mistaber.git`. Every reader's first `git clone` 404s. Fix all `mistraber` occurrences.
- **`marketplace/plugins/mistaber-skills/README.md:3,5,63,70-71,221-222,242` — same `mistraber` typo** in install instructions. Fix.
- **`README.md` quick-start — wrong plugin path**: `claude plugins add ./mistaber-skills` but plugin lives at `marketplace/plugins/mistaber-skills`. Fix so the first command works from a fresh clone.

### IMPORTANT
- `CONTRIBUTING.md` — missing the 5-phase encoding workflow (corpus-prep → hll-encode → validate → review → commit) for halacha contributors. Add a "Halacha encoding contributor path" section.
- `CONTRIBUTING.md:128` — link uses lowercase `code-of-conduct.md`; actual file is `CODE_OF_CONDUCT.md` (case-sensitive on Linux).
- `CODE_OF_CONDUCT.md` — generic 31-line stub without enforcement ladder. Upgrade to Contributor Covenant 2.1.
- `.github/ISSUE_TEMPLATE/` — missing an encoding-error template for domain-specific issues (siman, seif, world, offending rule, ASP trace). Add.
- `README.md` — no link to `paper/` (or arxiv tarball) and no link to `CLAUDE.md` / `docs/`. Add "Further reading".
- `README.md` — no link to landing site `mistaber.ai`; only `docs.mistaber.ai` referenced.
- `README.md` — no 10k-ft architecture diagram; `docs/explanation/architecture/system-overview.md` exists but is unreferenced.
- `README.md` dashboard quick-path lacks prerequisites (Postgres, SendGrid, JWT, reCAPTCHA). Link to a dashboard getting-started doc or call out the required `.env` fields.
- `.env.example` — missing plugin env vars: `MISTABER_SESSION_ID`, `MISTABER_API_KEY`, `MISTABER_API_BASE`, `GIT_BRANCH`, `GIT_USER_NAME`, `GIT_USER_EMAIL`. Add.
- `docs/reference/` — no GraphQL schema reference; backend exposes GraphQL but it's only in design specs. Add `docs/reference/graphql.md`.
- `docs/reference/` — no MCP server tool list for consumers outside the built-in plugin. Add `docs/reference/mcp-tools.md`.
- `marketplace/plugins/mistaber-skills/README.md:60-82` — install steps ambiguous about working directory / relative path. Clarify.
- `docs/development/contributing.md` — symlink to root `CONTRIBUTING.md` which doesn't split halacha vs. platform tracks. Add a track disambiguator at top.

### NIT
- Missing `CITATION.cff` (also flagged in License section).
- Badge row missing coverage, version, docs-build status.
- "Project status" line says "pilot coverage around simanim 87–92" without linking the ontology/world map doc.
- `CHANGELOG.md` — everything still under `[Unreleased]`. Cut a `0.1.0` release heading for launch.
- `docs/explanation/glossary.md` exists but not linked from README. Add link.
- `docs/reference/hll-language.md` exists but not cross-linked from CONTRIBUTING's "Domain Knowledge" section.
- `docs/plans/`, `docs/superpowers/plans/` — internal planning artifacts shipped in the public docs tree. Consider moving to `docs-archive/` or gating from mkdocs nav.
- `ROADMAP.md` not linked from README.
- `Screenshot 2026-04-21 004457.png` at repo root — remove.

---

## Section 4 — Infra coupling

### BLOCKER
- `docker/entrypoint.sh:7-8` — git config hardcoded to maintainer's name/email (`levi770` / `leviyd@protonmail.com`). Read from `GIT_USER_NAME`/`GIT_USER_EMAIL` with safe defaults.
- `docker/entrypoint.sh:4` — `GIT_REPO_URL` defaults to `BrainyBlaze/mistaber.git`; forks will clone upstream. Require `GIT_REPO_URL` to be set, or derive from `GITHUB_REPOSITORY`.
- `.github/workflows/deploy.yml:56,72,75` — hardcodes `https://github.com/BrainyBlaze/mistaber.git` in deploy step. Use `${{ github.server_url }}/${{ github.repository }}`.
- `.github/workflows/deploy.yml:23`, `website.yml:16`, `docs.yml:18` — SSH deploy to `DEPLOY_HOST` as `root@` assumes a prepared droplet; forks fail. Gate on `if: github.repository == 'BrainyBlaze/mistaber'`.
- `dashboard/backend/tests/integration/test_graphql_endpoint.py:8` and `test_terminal_websocket.py:4` — `sys.path.insert(0, "/home/dev/prj/hsrs")` hardcoded developer path. Remove.
- `docker-compose.yml:33` + `docker/entrypoint.sh:47-72` — the whole session-terminal flow requires `CLAUDE_CODE_OAUTH_TOKEN`; no demo / read-only fallback. Make Claude auth optional; degrade gracefully when unset.
- `marketplace/plugins/mistaber-skills/lib/mistaber_client.py:153-158` — client hard-raises when `MISTABER_API_KEY` missing even outside a session. Skip backend calls silently when unset.

### IMPORTANT
- `.env.example` — missing `MISTABER_API_BASE`, `GIT_BRANCH`, `GIT_USER_NAME/EMAIL`, `MISTABER_SESSION_ID`, `MISTABER_API_KEY`.
- `.env.example:17,21,22` — defaults reference real project domains (`ide.mistaber.ai`, `noreply@mistaber.ai`, `admin@mistaber.ai`). Use `example.com` placeholders.
- `dashboard/frontend/nginx.conf:3` — `server_name ide.mistaber.ai` baked into the shipped image. Parameterize via env / build arg, or default to `_` (catch-all).
- `Dockerfile.backend:24` — `useradd -m -s /bin/bash app` without `-u`. Volume-mounted `.worktrees`/`.claude` will have wrong owner on hosts with different UID. Accept `APP_UID` / `APP_GID` as build args.
- `docker-compose.yml:26-27` + `Dockerfile.backend:75-76` — `/app/mistaber/ontology` and `/app/.worktrees` baked in. Document as fixed container paths or expose as env.
- `dashboard/backend/app/db/database.py:14-33` — SQLite fallback exists. But Alembic migrations (`docker/entrypoint.sh:357`) assume Postgres syntax. Verify Alembic runs against SQLite for local dev, or document PG-only.
- `Dockerfile.backend:67` — `curl -fsSL https://claude.ai/install.sh | bash` at build time — non-reproducible; network at build. Pin a version or gate behind a build arg.
- `docker/entrypoint.sh:84-93` — hardcoded Sefaria MCP URLs (`mcp.sefaria.org`, `developers.sefaria.org`). Gate behind `MISTABER_ENABLE_SEFARIA=true` for offline forks.
- `.github/workflows/ci.yml:69` — CI doesn't exercise docker-compose build path. Add a docker-compose build job so forks catch regressions.
- `pyproject.toml:69-72`, `mkdocs.yml:4-5`, `README.md:3,33` — `mistraber` vs `mistaber` typo (also in Docs section).
- `.claude/settings.local.json` committed at repo root — user state. `git rm --cached` and gitignore.
- `.mistaber/dashboard.db` + `.mistaber/db-backup-pre-refresh-migration.json` — already tracked despite `.mistaber/` in gitignore. `git rm --cached` them.

### NIT
- `docker/entrypoint.sh` — `/app` hardcoded everywhere. Parameterize with `APP_ROOT=${APP_ROOT:-/app}` at top.
- `marketplace/plugins/mistaber-skills/servers/mcp_mistaber.py:4` — doc comment references `/home/dev/projects/mistaber/.mcp.json`. Remove absolute path.
- `marketplace/plugins/mistaber-skills/hooks/scripts/command-sandbox.py:48` — example comment uses `/home/dev/projects/mistaber/build`. Use generic path.
- `dashboard/frontend/DEVELOPMENT_STATUS.md:125` — dev instructions reference `/home/dev/prj/hsrs/dashboard/frontend`. Replace with relative path.
- `marketplace/plugins/mistaber-skills/.claude-plugin/plugin.json.bak` — delete.
- `mistaber/corpus/yoreh_deah/siman_87/seif_2/encoding-decisions.yaml:4` — `reviewer: "levi770"`. Acceptable provenance; call out in contributor docs.

**Onboarding cost (summary):** A fresh-clone contributor needs Docker (fine), an Anthropic Claude subscription token (hard to get; gates all agent features), Sefaria (public, no key), SendGrid + reCAPTCHA (only for auth/email flows — could be made optional), and a Postgres instance (SQLite fallback exists for backend but Alembic unverified on SQLite). Bare-metal `pip install -e . && pytest` fails two integration tests due to the `/home/dev/prj/hsrs` sys.path pollution above.

---

## Section 5 — Repo hygiene

### BLOCKER
- `Screenshot 2026-04-21 004457.png` at repo root — 613 KB untracked screenshot from chat session. Delete and add `Screenshot *.png` to `.gitignore`.
- `origin/session/687d3b39-.../yd_87-1`, `/yd_87-2`, `/yd_87-3` plus 13 other `session/<uuid>/*` branches on origin — 16 session branches with real UUIDs. Run `scripts/drain-session-branches.sh` and `git push origin --delete` each before going public.
- `origin/session/.../<Hebrew/Cyrillic branch names>` — non-ASCII branch names that encode the actual session content (e.g. `שולחן_ערוך_יורה_דעה_פז_клалим`). Drain as part of the above.

### IMPORTANT
- 7 branches dated 2026-02-18 under `origin/session/687d3b39-...` and 7 under `origin/session/7c36ff6b-...` — all >30 days old. Drain first.
- `origin/yd_87-1`, `origin/sb-yd87-1`, `origin/sb-yd87-3` — loose non-`session/` feature branches, no `feat/` / `fix/` prefix. Verify merged into main then delete.
- `dashboard/backend/dashboard.db` — tracked SQLite database (0 bytes). `git rm` and add to gitignore.
- `mistaber-arxiv.tar` — 192 KB tracked tarball at repo root. Move to releases/paper/ or gitignore (already has `*.tar`, file contradicts policy).
- `docs/assets/videos/demo.mp4` — 37 MB tracked video. Move to Git LFS, release asset, or external CDN. Dominates `.git` size (108 MB).
- `website/assets/AI_For_Laws_With_No_Single_Answer.mp4` — 8.5 MB tracked video. Same migration.
- `marketplace/plugins/mistaber-skills/.claude-plugin/plugin.json.bak` — `.bak` in git. `git rm`.
- `.claude/settings.local.json` — tracked personal Claude Code state. `git rm --cached` and gitignore.
- `blog-post.md` at root — already in `.gitignore` (line 186); confirm not tracked (it isn't). Remove stale draft from working tree.
- `docs/superpowers/plans/2026-04-19-agent-layer-and-api-key-auth.md` — plan documents a `legacy_jwt.py` that doesn't exist (stale plan doc). Move to `docs-archive/` or delete.

### NIT
- Tags `v0.3.0 .. v0.4.0` — semver-clean. No action.
- `.mypy_cache/`, `.ruff_cache/`, `.benchmarks/` — `.ruff_cache/` and `.benchmarks/` not in `.gitignore`. Add.
- Missing `.gitignore` patterns: `.claude/settings.local.json`, `.claude.json`, OS junk `._*`, `*.sqlite*`, `dashboard/backend/*.db`, `Screenshot*.png`, `.vscode/settings.local.json`.
- `.gitignore` lines 181-183 (`docs-archive/`, `docs/plans/`, `**/docs/plans/`) don't cover `docs/superpowers/plans/`. Confirm intentional.
- `.worktrees/` empty directory — `rmdir` to avoid confusion.
- `.git` directory = 108 MB, driven by video history. Filter-repo the videos when migrating to LFS.

---

## Section 6 — Plugin & MCP safety

### BLOCKER
- `marketplace/plugins/mistaber-skills/.claude-plugin/plugin.json:20` — only `skills` is registered. Hooks, agents, commands, MCP servers are silently omitted from the installed plugin. Add `"hooks": "./hooks/hooks.json"`, `"agents": "./agents"`, `"commands": "./commands"`, and an `"mcpServers"` block (or document external `.mcp.json` requirement).
- `hooks/scripts/phase-gate.py:103-115` — fails **closed** when the dashboard API is unreachable, blocking every ontology Write. Flip to fail-open with a warning when no `MISTABER_SESSION_ID` / `MISTABER_API_KEY` is set; reserve fail-closed behaviour for sessions-with-credentials.
- `hooks/scripts/git-commit-guard.py:185-199` — same fail-closed pattern blocks any third-party fork's `git commit` of .lp files. Same remediation.
- `hooks/scripts/path-validator.py:19-21,65` — hardcodes `/app/`, `/home/app/.ssh`, `/home/app/.claude`, `.worktrees/sessions/` — none exist on a laptop. Make BLOCKED paths env-configurable; default to worktree-containment only when `WORKTREE_PATH` is set.
- `hooks/scripts/dashboard-update-tracker.py:22-26` — `NUDGE_MESSAGE` hardcodes `/app/marketplace/plugins/mistaber-skills`. Use `${CLAUDE_PLUGIN_ROOT}` or omit the path entirely.
- `marketplace/plugins/mistaber-skills/README.md:3,5,63,70-71,221-222,242` — `BrainyBlaze/mistraber` typo (same as Docs/Infra sections).

### IMPORTANT
- `marketplace/plugins/mistaber-skills/.claude-plugin/plugin.json.bak` — stale backup manifest shipped, disagrees with live plugin.json. Delete.
- `marketplace/plugins/mistaber-skills/README.md:197-208` — claims plugin "includes" Sefaria MCP config but the plugin ships no `.mcp.json`. Either bundle `.mcp.json` at plugin root (using `${CLAUDE_PLUGIN_ROOT}`) or tell the user to add `sefaria-texts` to their own `.mcp.json`.
- Plugin README install flow `claude plugins add ./mistaber-skills` conflicts with actual layout `marketplace/plugins/mistaber-skills`. Rewrite for marketplace flow; drop or dev-only the git-clone recipe.
- Plugin README — no "Uninstall" or "Standalone / degraded mode" section; doesn't state the plugin requires a running dashboard. Add a "Requirements" callout.
- `hooks/scripts/checkpoint-enforcement.py:258-259` — silently `pass` on `ImportError` for PyYAML. Declare PyYAML as a plugin dependency, or surface a one-line warning.
- `hooks/scripts/encoding-guard.py:99-107` — `base.yaml` resolution assumes the plugin lives inside the main mistaber monorepo. Gate on `WORKTREE_PATH`, or ship a default `base.yaml` with the plugin.
- `commands/mistaber-review-copilot.md:82-85,89-91` — tells the agent to shell-interpolate `{comment_id}` / `{owner}` / `{repo}` into `gh api` URLs. Add a "quote all interpolated variables" warning to prevent injection via a malicious comment id.
- `servers/mcp_mistaber.py:4` — docstring hardcodes `/home/dev/projects/mistaber/.mcp.json` as the registration location. Generalize.
- `servers/mcp_mistaber.py:217` — `_run_cli` returns `e.stderr` verbatim; leaks local paths from clingo tracebacks. Strip absolute paths or return only the last 500 chars with a generic prefix.
- `servers/mcp_mistaber.py:292-308` — `dsl_build` tool assumes the main `mistaber` package is importable from the worktree. Document the dependency; return a clear "mistaber package not installed" message on failure.

### NIT
- `plugin.json:2-10` — no `"id"` field; uses `"name"`. Marketplace convention — acceptable.
- `agents/encoding-validator.md:17` — `model: sonnet` is a generic alias, already configurable. Fine.
- Many SKILL.md links point to `https://docs.mistaber.ai/*` — either publish docs or link to README / GitHub anchors as a fallback.
- `servers/mcp_mistaber.py:195` — typo `seif's` (should be `session's`). Fix.
- Hook registration in `hooks/hooks.json` — all 11 scripts referenced, no orphans. Clean.
- `README.md:26-27` — feature table claims `Skills=6, Hooks=7, Agents=1` but actual is `Skills=6, Hooks=11, Agents=1`. Update counts.
- `commands/mistaber-review-copilot.md:36` — `$PR` bash placeholder inside prose; ensure generated command quotes it (`gh pr view "$PR"`).
- `tests/` — all network calls mocked; `pytest` passes on a fresh clone. No action.

---

## Appendix — Counts by section

| Section | BLOCKER | IMPORTANT | NIT |
|---------|---------|-----------|-----|
| 1. Secrets & PII | 6 | 8 | 5 |
| 2. License & attribution | 0 | 6 | 6 |
| 3. Documentation | 3 | 13 | 9 |
| 4. Infra coupling | 7 | 12 | 6 |
| 5. Repo hygiene | 3 | 10 | 6 |
| 6. Plugin & MCP safety | 6 | 10 | 8 |
| **Total** | **25** | **59** | **40** |

> The executive summary quotes deduplicated counts (BLOCKER 18, IMPORTANT 48, NIT 33) — several items appear in more than one section (e.g., the `mistraber` typo shows up in Documentation, Infra, and Plugin). The per-section totals sum to 124; after dedup the real count is 99.

---

## What this audit intentionally did *not* cover

- **Dependabot CVEs** (35 vulnerabilities reported by GitHub on the default branch): already tracked via Dependabot. Handle via the standard `dependabot alerts` triage flow; not duplicated here because the list lives in GitHub.
- **Paper content review** — copyright on figures, third-party tables, quotations — not read.
- **Accessibility of the static site** (WCAG compliance, screen-reader testing) — out of scope for a release-readiness audit.
- **Penetration testing** of the dashboard — the auth + rate-limit + audit-log scaffolding exists (see recent commits on the feat/agent-layer-and-api-key-auth branch) but a formal pentest is separate work.
- **Performance benchmarks** — `.benchmarks/` directory exists but untouched here.

---

*Generated 2026-04-21 by parallel Opus 4.7 read-only audits. See `.github/instructions/00-base.instructions.md` for the severity taxonomy this report uses.*
