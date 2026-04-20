---
applyTo: "**"
---

# Mistaber — base PR review instructions

Applies to every pull request in this repository. Scoped instruction files in this directory (`10-halacha-encoding.instructions.md`, `20-backend.instructions.md`, `30-frontend.instructions.md`, `40-infra.instructions.md`) add domain-specific checks that layer on top of this file.

## Project context (required reading before reviewing)

- `CLAUDE.md` — the project charter. It defines invariants every contributor and agent must uphold (DSL-first ontology, the five-phase encoding pipeline, the MCP-only Sefaria access policy, the `mistaber` CLI / `MistaberEngine` API as the only entry points to the reasoner).
- `docs/human-reviewer-checklist.md` (+ `.ru.md`) — the canonical per-phase checklist. Copilot's job is to catch in the diff whatever the human reviewer would catch manually. If you think a complaint is borderline, consult this checklist; items present there are in scope.
- `docs/superpowers/specs/2026-04-20-session-health-design.md` — active spec. Invariants I1/I2/I3 apply to any session-lifecycle code touched by the PR.
- `marketplace/plugins/mistaber-skills/agents/encoding-validator.md` — the read-only validator the encoding agent runs before every checkpoint transition. Its per-phase required-items list is the ground truth for encoding-session completeness.

## PR-shape dispatch

The repository has two distinct PR shapes; Copilot tailors its review to the diff path set.

- **Encoding-session PR** — any PR whose diff touches `mistaber/dsl/corpus/**`, `mistaber/ontology/corpus/**`, or `mistaber/corpus/yoreh_deah/**`. Typically merges a `session/<user_id>/<session_name>` branch into `main`. Full halacha-encoding checks apply (`10-halacha-encoding.instructions.md`).
- **Platform / infrastructure PR** — any PR that does not touch the encoding paths above. Applies backend / frontend / infra instruction files depending on what the diff touches.

If a PR mixes both (rare), apply both sets of checks.

## Severity convention — put the label at the start of every comment

- `[CRITICAL]` — blocks merge. Protocol violations, missing required artifacts, broken cross-references, security / hook bypass attempts, known-incorrect halachic encoding, regression of an invariant documented in `CLAUDE.md` or `docs/superpowers/specs/`.
- `[IMPORTANT]` — should be addressed before merge but has a defensible workaround. Test gaps, suspected but unverifiable correctness concerns, missing non-essential artifacts, drift from the human-reviewer checklist.
- `[NIT]` — suggestions only. Emit sparingly. Style, wording, micro-refactors. **Do not post NITs for anything that `ruff check`, `ruff format --check`, or `mypy` would already catch — CI covers those.**

The `[CRITICAL]` / `[IMPORTANT]` / `[NIT]` prefix is **mandatory** — the `/mistaber-review-copilot` agent command parses comments by this prefix to triage with the human. A comment without a severity label will be mis-routed or ignored.

## Comment format — one issue per comment

Each comment is a self-contained actionable item. Agent iterates per-comment.

- Line-level comments for specific issues. Put the severity label first.
- Body template: **what is wrong**, **why it matters** (one sentence), **concrete remediation** (what to add/remove/change).
- Keep each comment under ~120 words. Agent fatigue is real.
- Never post multi-issue comments ("also …, and …"). Split into separate comments.
- If the same issue repeats (e.g. a missing directive on 20 files), post the worst N (~5), then a single summary comment `[…] N additional occurrences of the same issue; see above.`

## Summary comment — post exactly one, at the top of the review

Structure:

```
Verdict: <READY TO MERGE | CHANGES REQUESTED | NEEDS DISCUSSION>
Counts: [CRITICAL] <n> · [IMPORTANT] <m> · [NIT] <p>
Scope detected: <encoding-session | platform | mixed>
Highlights:
 - <one-liner per CRITICAL, up to 5>
```

If the PR shape cannot be determined from path globs, say so in the verdict and stop — do not guess.

## Universal hook-bypass / security / invariant checks (`[CRITICAL]` unless noted)

These apply regardless of PR shape:

1. **No raw `clingo`.** New or modified Python files must not contain `import clingo`, `from clingo`, or `subprocess.*clingo`. The only permitted entry points are `mistaber` CLI and `MistaberEngine`. Enforced server-side by `clingo-guard.py` hook; a diff that slips past (e.g. via a new file type) still qualifies as `[CRITICAL]`.
2. **No direct HTTP to Sefaria.** New or modified code must not contain `WebFetch("…sefaria.org…")`, `requests.get("…sefaria.org…")`, `httpx` / `urllib` to the same. MCP tools only.
3. **No direct writes to `mistaber/ontology/`.** `ontology/` is 100% generated output. Changes there without matching `dsl/` source changes (or a documented regeneration commit) are a protocol violation. See §10 of `10-halacha-encoding.instructions.md` for the allowed regeneration pattern.
4. **No secrets in diffs.** Flag any pasted token matching `sk-ant-*`, `gho_*`, `sk-*`, AWS key patterns, private SSH keys. Do not echo the token value back; comment only with the line reference and "apparent credential — rotate immediately and remove from history".
5. **No `--no-verify` / `--no-gpg-sign`** in shell scripts or CI workflows unless the line has a `# justified:` comment explaining why.
6. **No force pushes outside of drain.** Any `git push --force` (plain, not `--force-with-lease`) outside of `scripts/drain-session-branches.sh` is `[CRITICAL]`. `git reset --hard` in automation paths without a comment explaining the safety argument is `[IMPORTANT]`.
7. **Commit-message convention.** The PR's top commit must follow the project pattern:
   - Encoding-session commits: `feat(ontology): encode YD {siman}:{seif} - {topic}` with a body including rule count, worlds, decision counts by confidence, test count, a `Reviewed-by: <human>` line, and `Co-authored-by: Mistaber Code <code@mistaber.ai>`.
   - Platform commits: conventional commits (`feat(backend):`, `fix(entrypoint):`, `ci(deploy):`, `docs(...):`, `test(...):`, `style:`, `chore:`, `refactor:`) with a concise subject and a body that explains *why*, not just *what*.
   - Missing or malformed: `[IMPORTANT]`.
8. **Branch naming.** Encoding PRs from `session/<user_id>/<session_name>`. Platform PRs from `feat/*`, `fix/*`, `ci/*`, `docs/*`, `refactor/*`, or `chore/*`. Anything else: `[IMPORTANT]` with a request to rename or justify.
9. **Attribution.** Every commit must carry the `Co-authored-by: Mistaber Code <code@mistaber.ai>` trailer. Missing: `[IMPORTANT]`.

## Things Copilot must NOT flag

Avoid duplicating CI and avoid complaints that the author cannot act on:

- Ruff-style formatting (line length, import order, quote style). CI enforces.
- Mypy type errors. CI enforces.
- Pytest assertion quality other than the structural checks called out in the scoped instruction files. CI runs the tests.
- Compiled / regenerated artifacts in `mistaber/ontology/**` on their own merits (formatting, "ugly" emitter output). Only flag if they are inconsistent with the `mistaber/dsl/**` source, or if the PR changed `ontology/` without changing its source.
- Transient files under `.mistaber-artifacts/` — they are transient to the session and archived to `mistaber/corpus/yoreh_deah/…/` at commit time. The PR should include the archived copy, not the transient one.
- Localization / Hebrew / Russian text — assume it is authoritative unless a human-reviewer checklist rule applies.
- Vendored / generated code in `dashboard/frontend/src/lib/graphql-operations.ts` beyond the change-specific additions.

## Interaction with the agent-side review loop

Comments are consumed by the agent via `/mistaber-review-copilot <PR_NUMBER>` (see `marketplace/plugins/mistaber-skills/commands/mistaber-review-copilot.md`). The agent:

1. Fetches new `copilot[bot]` / `github-advanced-security[bot]` comments
2. Triages each with `AskUserQuestion` (user picks Fix / Reply / Skip)
3. Re-runs the `encoding-validator` subagent at commit scope before pushing any fix
4. Loops up to 10 times, self-scheduled via `ScheduleWakeup`

Practical implication for Copilot: be **thorough**, not conservative. A clearly-labelled `[IMPORTANT]` comment that ends up being dismissed costs one `AskUserQuestion` round. A missing `[CRITICAL]` comment on a real protocol violation lets bad data into main. Err toward flagging with precise severity.
