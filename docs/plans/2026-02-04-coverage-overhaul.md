# Coverage Overhaul Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Wire corpus coverage data from `corpus-manifest.yaml` through the GraphQL backend to the fully-built frontend views so the Coverage tab displays real encoding progress.

**Architecture:** Three-layer fix: (1) register the existing `corpusCoverage` query in the GraphQL schema, (2) fix section data bugs and progress calculation in the corpus resolver, (3) replace stub `coverage` resolver with real metrics derived from the manifest. The frontend is already complete — `views/CoverageView.tsx` composes all 6 sub-components with data mapping helpers. `EditorViews/CoverageView.tsx` is dead code (not imported anywhere) and can be deleted.

**Tech Stack:** Strawberry GraphQL (Python), React 19 + React Query + Zustand (frontend), YAML manifest as source of truth.

---

### Task 1: Register `corpusCoverage` Query in GraphQL Schema

This is the critical fix. The resolver and types exist but were never wired to the schema.

**Files:**
- Modify: `dashboard/backend/app/graphql/schema.py:8-29` (imports) and `:135-143` (add field after `coverage`)

**Step 1: Add imports to schema.py**

Add these two imports to `schema.py`:

```python
# After line 19 (from app.graphql.types.coverage import CoverageReport)
from app.graphql.types.corpus import CorpusCoverage

# After line 29 (from app.graphql.resolvers.coverage import get_coverage as _get_coverage)
from app.graphql.resolvers.corpus import get_corpus_coverage as _get_corpus_coverage
```

**Step 2: Add `corpus_coverage` field to Query class**

Add this field after the existing `coverage` field (after line 143):

```python
    @strawberry.field
    def corpus_coverage(self) -> CorpusCoverage:
        """
        Get corpus encoding coverage from corpus-manifest.yaml.

        Returns:
            CorpusCoverage with sections, progress, and encoded seifim
        """
        return _get_corpus_coverage()
```

**Step 3: Verify schema compiles**

Run: `cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "from app.graphql.schema import schema; print('Fields:', [f.name for f in schema.schema.query_type.fields])"`

Expected: Field list includes `corpusCoverage` (Strawberry auto-converts snake_case to camelCase).

**Step 4: Commit**

```bash
git add dashboard/backend/app/graphql/schema.py
git commit -m "feat(schema): register corpusCoverage query in GraphQL schema"
```

---

### Task 2: Fix Corpus Resolver Bugs (Sections + Progress)

Two bugs in `corpus.py`:
1. `dam` and `melicha` sections overlap (both siman 69-78) — melicha should be 79-86
2. Progress percent uses hardcoded `400 * 10 = 4000` total seifim — should derive from sections

**Files:**
- Modify: `dashboard/backend/app/graphql/resolvers/corpus.py:60-65` (sections) and `:170-174` (progress)

**Step 1: Fix section ranges**

Replace the `YOREH_DEAH_SECTIONS` definition with correct, non-overlapping ranges:

```python
YOREH_DEAH_SECTIONS = [
    {"id": "dam", "name": "Dam", "name_hebrew": "דם", "siman_start": 69, "siman_end": 78},
    {"id": "melicha", "name": "Melicha", "name_hebrew": "מליחה", "siman_start": 79, "siman_end": 86},
    {"id": "basar-bechalav", "name": "Basar Bechalav", "name_hebrew": "בשר בחלב", "siman_start": 87, "siman_end": 97},
    {"id": "taaruvot", "name": "Taaruvot", "name_hebrew": "תערובות", "siman_start": 98, "siman_end": 111},
]
```

**Step 2: Fix progress percent calculation**

In `get_corpus_coverage()` (around line 170-174), replace the hardcoded estimate:

```python
    # OLD (hardcoded):
    # estimated_total = 400 * 10  # ~4000 seifim total
    # percent_complete = (total_seifim / estimated_total * 100) if estimated_total > 0 else 0.0

    # NEW (derived from sections):
    # Calculate section coverage first, then derive total from sections
```

The fix: move section calculation BEFORE progress calculation, then derive `estimated_total` from the sections' `total_seifim` sum:

```python
    # Parse encoded seifim first (needed for section calculation)
    encoded_seifim = _parse_encoded_seifim(manifest)

    # Calculate section coverage
    sections = [
        _calculate_section_coverage(section, encoded_seifim)
        for section in YOREH_DEAH_SECTIONS
    ]

    # Derive total from sections instead of hardcoding
    estimated_total = sum(s.total_seifim for s in sections)
    percent_complete = (total_seifim / estimated_total * 100) if estimated_total > 0 else 0.0

    progress = CorpusProgress(
        total_simanim_started=progress_data.get("total_simanim_started", 0),
        total_seifim_encoded=total_seifim,
        total_rules=progress_data.get("total_rules", 0),
        total_makor=progress_data.get("total_makor", 0),
        percent_complete=round(percent_complete, 2),
    )
```

**Step 3: Verify**

Run: `cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "from app.graphql.resolvers.corpus import get_corpus_coverage; c = get_corpus_coverage(); print('Sections:', [(s.id, s.siman_range) for s in c.sections]); print('Progress:', c.progress.percent_complete)"`

Expected: Four non-overlapping sections (69-78, 79-86, 87-97, 98-111). Progress percent derived from section totals, not 4000.

**Step 4: Commit**

```bash
git add dashboard/backend/app/graphql/resolvers/corpus.py
git commit -m "fix(corpus): correct section ranges and derive progress from sections"
```

---

### Task 3: Replace Stub Coverage Resolver with Real Metrics

The `coverage.py` resolver returns hardcoded zeros. Replace with real metrics from the corpus manifest per the design mapping:
- **code → Test pass rate** (`tests_passed / tests_total`)
- **feature → Encoding coverage** (`seifim encoded / estimated total`)
- **api → Source attribution rate** (`seifim with makor / total encoded`)

**Files:**
- Modify: `dashboard/backend/app/graphql/resolvers/coverage.py` (full rewrite)

**Step 1: Implement real coverage resolver**

Replace the entire file content with:

```python
# dashboard/backend/app/graphql/resolvers/coverage.py
"""Resolvers for coverage queries - derives metrics from corpus manifest."""

from app.graphql.types.coverage import CoverageReport, CoverageMetric
from app.graphql.resolvers.corpus import get_corpus_coverage


def get_coverage() -> CoverageReport:
    """
    Get coverage report derived from corpus-manifest.yaml.

    Maps corpus data to three coverage dimensions:
    - code: test pass rate (tests_passed / tests_total across encoded seifim)
    - feature: encoding coverage (seifim encoded / estimated total)
    - api: source attribution rate (seifim with makor / total encoded)

    Returns:
        CoverageReport with real metrics from the manifest
    """
    corpus = get_corpus_coverage()

    # --- Test pass rate (mapped to "code") ---
    tests_passed = 0
    tests_total = 0
    untested = []
    for seif in corpus.encoded_seifim:
        if seif.tests_total is not None and seif.tests_total > 0:
            tests_passed += seif.tests_passed or 0
            tests_total += seif.tests_total
        else:
            untested.append(seif.reference)

    test_pct = (tests_passed / tests_total * 100) if tests_total > 0 else 0.0

    code = CoverageMetric(
        percentage=round(test_pct, 1),
        covered=tests_passed,
        total=tests_total,
        uncovered_items=untested,
    )

    # --- Encoding coverage (mapped to "feature") ---
    total_estimated = sum(s.total_seifim for s in corpus.sections)
    encoded_count = corpus.progress.total_seifim_encoded
    encoding_pct = (encoded_count / total_estimated * 100) if total_estimated > 0 else 0.0

    uncovered_sections = [
        f"{s.name} ({s.siman_range}): {s.encoded_seifim}/{s.total_seifim}"
        for s in corpus.sections
        if s.encoded_seifim < s.total_seifim
    ]

    feature = CoverageMetric(
        percentage=round(encoding_pct, 1),
        covered=encoded_count,
        total=total_estimated,
        uncovered_items=uncovered_sections,
    )

    # --- Source attribution rate (mapped to "api") ---
    with_makor = sum(1 for s in corpus.encoded_seifim if s.makor_count and s.makor_count > 0)
    total_encoded = len(corpus.encoded_seifim)
    makor_pct = (with_makor / total_encoded * 100) if total_encoded > 0 else 0.0

    without_makor = [
        s.reference for s in corpus.encoded_seifim
        if not s.makor_count or s.makor_count == 0
    ]

    api = CoverageMetric(
        percentage=round(makor_pct, 1),
        covered=with_makor,
        total=total_encoded,
        uncovered_items=without_makor,
    )

    aggregate = (code.percentage + feature.percentage + api.percentage) / 3

    return CoverageReport(
        code=code,
        feature=feature,
        api=api,
        aggregate=round(aggregate, 1),
    )
```

**Step 2: Verify the coverage query returns real data**

Run: `cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "from app.graphql.resolvers.coverage import get_coverage; c = get_coverage(); print('Code (tests):', c.code.percentage, c.code.covered, '/', c.code.total); print('Feature (encoding):', c.feature.percentage, c.feature.covered, '/', c.feature.total); print('API (makor):', c.api.percentage, c.api.covered, '/', c.api.total)"`

Expected:
- Code (test pass rate): 100.0% (12/12 from YD 89:1)
- Feature (encoding): ~0.5% (2 / ~390 estimated seifim)
- API (source attribution): 50.0% (1/2 — only YD 89:1 has makor_count)

**Step 3: Commit**

```bash
git add dashboard/backend/app/graphql/resolvers/coverage.py
git commit -m "feat(coverage): derive real metrics from corpus manifest"
```

---

### Task 4: Delete Dead EditorViews/CoverageView.tsx

`EditorViews/CoverageView.tsx` uses `useCoverage()` to show stub code/feature/API cards. It's not imported anywhere — `AppShell.tsx` routes to `views/CoverageView.tsx` which already composes all 6 sub-components. Delete the dead code.

**Files:**
- Delete: `dashboard/frontend/src/components/EditorViews/CoverageView.tsx`

**Step 1: Verify it's truly unused**

Run: `grep -r "EditorViews/CoverageView" dashboard/frontend/src/`

Expected: Zero matches.

**Step 2: Delete the file**

```bash
rm dashboard/frontend/src/components/EditorViews/CoverageView.tsx
```

**Step 3: Commit**

```bash
git add -A dashboard/frontend/src/components/EditorViews/CoverageView.tsx
git commit -m "chore: delete unused EditorViews/CoverageView.tsx"
```

---

### Task 5: Restart Backend and Verify Full Stack

After all backend changes, restart the server and verify the frontend renders correctly.

**Files:**
- No file changes — runtime verification only

**Step 1: Restart the backend**

```bash
pkill -f "uvicorn app.main:app" || true
sleep 1
cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend
uvicorn app.main:app --host 0.0.0.0 --port 8001 &
sleep 3
```

**Step 2: Verify corpusCoverage query**

```bash
curl -s http://localhost:8001/graphql -H 'Content-Type: application/json' \
  -d '{"query": "{ corpusCoverage { version lastUpdated progress { totalSimanimStarted totalSeifimEncoded totalRules totalMakor percentComplete } sections { id name nameHebrew simanRange simanStart simanEnd totalSimanim encodedSimanim totalSeifim encodedSeifim percent } encodedSeifim { reference siman seif status rulesCount testsTotal testsPassed encodedDate } } }"}' | python -m json.tool
```

Expected:
- `version`: "1.0", `progress.totalSimanimStarted`: 2
- `sections`: 4 sections with ranges 69-78, 79-86, 87-97, 98-111
- `encodedSeifim`: 2 entries (YD 87 base, YD 89:1)

**Step 3: Verify coverage query**

```bash
curl -s http://localhost:8001/graphql -H 'Content-Type: application/json' \
  -d '{"query": "{ coverage { code { percentage covered total } feature { percentage covered total } api { percentage covered total } aggregate } }"}' | python -m json.tool
```

Expected: code=100% (tests), feature=~0.5% (encoding), api=50% (makor). Not the old 0/0/100 stub.

**Step 4: Check frontend renders**

Open http://localhost:5173. Navigate to Coverage tab:
- Sidebar: CoverageSummary with Encoding/Tests/Approval mini progress bars
- Sidebar: CoverageNavigation with section tree
- Main: CoverageHeader with stats
- Section chips (Dam, Melicha, Basar Bechalav, Taaruvot) selectable
- Heatmap renders with 2 encoded cells (YD 87, YD 89:1)
- Quality Metrics and Activity Timeline show data from YD 89:1

---

## Summary

| Task | What | Files Changed |
|------|------|---------------|
| 1 | Wire `corpusCoverage` query to schema | `schema.py` |
| 2 | Fix section ranges + progress calculation | `corpus.py` |
| 3 | Replace stub coverage with real metrics (code=tests, feature=encoding, api=makor) | `coverage.py` |
| 4 | Delete dead EditorViews/CoverageView.tsx | `EditorViews/CoverageView.tsx` |
| 5 | Restart and full-stack verification | None (runtime) |

**Design mapping (per approved design):**
- `code` → Test pass rate (`tests_passed / tests_total`)
- `feature` → Encoding coverage (`seifim encoded / estimated total`)
- `api` → Source attribution rate (`seifim with makor / total encoded`)

**Frontend note:** `views/CoverageView.tsx` (482 lines) already composes all 6 sub-components with data mapping helpers. `AppShell.tsx` already routes to it. No frontend changes needed — only backend wiring.
