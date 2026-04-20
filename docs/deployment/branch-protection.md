# GitHub branch protection for `main`

This repo relies on `.github/workflows/ci.yml` for pre-merge validation.
Required status checks must be configured in the GitHub UI
(Settings → Branches → Branch protection rules → `main`) because they
can't be declared from a workflow file.

## Required status checks

Enable "Require status checks to pass before merging" and add the
following job names (exact spellings — any drift between this list and
the workflow job IDs will cause branch protection to silently not
enforce):

- `Lint` — runs `ruff check .` and `ruff format --check .`
- `Type Check` — runs `mypy --config-file pyproject.toml`
- `Test (Python 3.10)` — `pytest --tb=short -q` on Python 3.10
- `Test (Python 3.11)` — `pytest --tb=short -q` on Python 3.11
- `Test (Python 3.12)` — `pytest --tb=short -q` on Python 3.12

"Require branches to be up to date before merging" should also be on so
that each PR's CI is against current `main`.

## What the agent pipeline enforces before a PR is opened

Independent of GitHub branch protection, the encoding pipeline's commit
phase runs an `encoding-validator` subagent at commit scope that executes
the same `ruff + mypy + pytest` matrix locally. Failures block the
checkpoint transition and therefore block `gh pr create`. GitHub branch
protection is defense-in-depth against changes that bypass the agent
pipeline (e.g. human commits).

## Verification

After configuring, open any PR and confirm the "Required" label appears
next to each of the five checks above in the PR status panel. A PR with
a missing required check cannot merge.
