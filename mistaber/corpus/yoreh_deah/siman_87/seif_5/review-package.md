# Review Package — SA Yoreh De'ah 87:5
# Phase 4: Human Review (Extension Session)

**Session:** 3a4dec19-d7fe-4ec4-a05e-256914710d3d
**Reviewer:** RNekhoda
**Date:** 2026-05-24
**Scope:** Full re-review — original encoding (ED-87-5-001..004) + Shach minhag layer (ED-87-5-005..008)

---

## Executive Summary

**Reference:** SA Yoreh De'ah 87:5
**Topic:** Eggs found inside slaughtered poultry — status with dairy
**Worlds:** mechaber (unconditional SA ruling) + rema/shach (Ashkenazi minhag layer)
**Complexity:** 8/10

### Encoding Metrics

| Metric | Value |
|--------|-------|
| Rules encoded | 5 (3 mechaber + 2 rema/shach) |
| Worlds covered | mechaber, rema, shach, ashk_ah, ashk_mb, levush (via inheritance) |
| New predicates | 13 |
| Encoding decisions | 8 (4 original + 4 extension) |
| Known limitations | 4 (KL-87-5-001..004) |
| Tests | 34/34 passed |

### Phase Status

| Phase | Status |
|-------|--------|
| Corpus Preparation | ✅ Approved (original + extension) |
| HLL Encoding | ✅ Approved (original + extension) |
| Validation | ✅ Passed (34/34 tests) |

### Key Design Decisions

1. **Forbidden event = achiila**, not bishul (Shach 87:11 clarifies SA language)
2. **gmurah = white AND yolk** (Rashba definition; SA rejects Rashi's lenient view)
3. **Ashkenazi minhag narrows SA heter**: hard-shell → heter; soft-shell → chumra(minhag_regional) via Shach 87:10
4. **Rema rules are NOT duplicates of mechaber** — they deliberately narrow `is_gmurah_egg_mixture` to `is_hard_shell_gmurah_egg_mixture`
5. **shach remains commentator-layer** — `world(shach)` absent; `asserts(shach,...)` documentational only

---

## Source Verification

### Primary Text (SA YD 87:5)

**Hebrew:**
> ביצים הנמצאים בעופות אם הם גמורות, דהיינו שיש להם חלבון וחלמון, אע"פ שהיא מעורה בגידים הרי זה גמורה ומותר לאכלה בחלב. אבל אם אין לה אלא חלמון, אסור לבשלם בחלב. אבל אם אכלם בפני עצמם מותר לאכול אחריהם גבינה או חלב.

**English:**
> Eggs found in poultry — if complete (white and yolk), even if embedded in sinews: mutar with milk.
> If only yolk: forbidden [to eat] with milk.
> If eaten alone first: dairy permitted afterward.

### Extension Sources (Shach Minhag Layer)

- **Shach YD 87:10** — lechatchila restriction for gmurah eggs with soft/incompletely-calcified shell (קרום רך); cites Rashbam, Mordechai, Agudah, Sha'arei Dura
- **Rashbam, Chullin 140b** — distinguishes hard-shell (mutar) vs. soft-shell (lechatchila restriction)
- **Pitchei Teshuva YD 87:12 / Yaavetz I:102** — scope gate: seif 5 applies only to post-slaughter eggs (is_beitza_of), not laid eggs

---

## Encoding Review

### Mechaber World (seif_5.hll)

| Rule ID | Head | Condition | Madrega |
|---------|------|-----------|---------|
| `r_bb_seif5_gmurah_heter` | `heter(achiila, M)` | `is_gmurah_egg_mixture(M)` | — |
| `r_bb_seif5_yolkonly_issur` | `issur(achiila, M, d_rabanan)` | `is_non_gmurah_egg_mixture(M)` | d_rabanan |
| `r_bb_seif5_after_alone_heter` | `heter(achiila, E)` | `no_basar_waiting_restriction(E)` | — |

> Note: heter rules carry no @madrega — madrega is a property of prohibitions, not permissions.

### Rema/Shach Minhag Layer

| Rule ID | File | Head | Condition | Madrega |
|---------|------|------|-----------|---------|
| `r_rema_seif5_gmurah_heter` | rema.hll | `heter(achiila, M)` | `is_hard_shell_gmurah_egg_mixture(M)` | — |
| `r_rema_seif5_softshell_minhag` | rema.hll | `chumra(achiila, M, minhag_regional)` | `is_soft_shell_gmurah_egg_mixture(M)` | minhag |

**Narrowing pattern** (explicitly documented in rema.hll):
```
Mechaber: heter :- is_gmurah_egg_mixture(M)          ← any gmurah egg
Rema:     heter :- is_hard_shell_gmurah_egg_mixture   ← hard-shell only
          chumra :- is_soft_shell_gmurah_egg_mixture  ← soft-shell → minhag
```

### World Inheritance Verification

| World | Hard-shell gmurah + dairy | Soft-shell gmurah + dairy |
|-------|--------------------------|--------------------------|
| mechaber | heter(achiila) | heter(achiila) |
| rema | heter(achiila) | chumra(minhag_regional) |
| ashk_ah | heter(achiila) | chumra(minhag_regional) |
| ashk_mb | heter(achiila) | chumra(minhag_regional) |
| levush | heter(achiila) | chumra(minhag_regional) |
| sefardi_yo | heter(achiila) | heter(achiila) |
| peri_toar | heter(achiila) | heter(achiila) |

---

## Validation Evidence

### Test Results

| Suite | Passed | Failed | Total |
|-------|--------|--------|-------|
| Tech health | 20 | 0 | 20 |
| Path discipline | 1 | 0 | 1 |
| Tech health YD 87:5 | 4 | 0 | 4 |
| Archived corpus seif_5 | 9 | 0 | 9 |
| **Total** | **34** | **0** | **34** |

### QA Exam Results

| Questions | Passed | Failed |
|-----------|--------|--------|
| Q001–Q015 (original) | 15 | 0 |
| Q016–Q019 (minhag extension) | 4 | 0 |
| **Total** | **19** | **0** |

### Build

- 38 HLL files compiled, 0 errors, 0 warnings
- 354 predicates, 49 sorts, 126 enum values, 11 worlds, 2 interpretations

---

## Encoding Decisions Review

| ID | Type | Confidence | Session | Status |
|----|------|-----------|---------|--------|
| ED-87-5-001 | event_identification | definitive | original | ✅ Approved |
| ED-87-5-002 | feature_selection | definitive | original | ✅ Approved |
| ED-87-5-003 | category_assignment | definitive | original | ✅ Approved |
| ED-87-5-004 | boundary_case | definitive | original | ✅ Approved |
| ED-87-5-005 | feature_selection | definitive | 2026-05-24 | ✅ Approved |
| ED-87-5-006 | category_assignment | probable | 2026-05-24 | ✅ Approved |
| ED-87-5-007 | boundary_case | definitive | 2026-05-24 | ✅ Approved |
| ED-87-5-008 | event_identification | definitive | 2026-05-24 | ✅ Approved |

---

## Known Limitations

| ID | Area | Severity | Status |
|----|------|----------|--------|
| KL-87-5-001 | Makor chain depth (R2 — Rashba) | minor | open |
| KL-87-5-002 | Makor chain depth (R3 — Shach 87:12) | minor | open |
| KL-87-5-003 | Shach lechatchila missing | minor | **resolved** (this session) |
| KL-87-5-004 | world(shach) promotion risk | minor | documented (shach.hll warning + KL entry) |

---

## Open Questions

None blocking. All architectural questions raised during the session have been resolved or documented as KL entries.

---

## Session-Completion Readiness (preview for commit)

- [x] DSL source: `mistaber/dsl/corpus/yd_87/seif_5.hll` — exists, matches validation artifacts
- [x] Archive path: `mistaber/corpus/yoreh_deah/siman_87/seif_5/` — already partially populated (original session); extension artifacts ready to merge
- [ ] `mistaber/corpus/corpus-manifest.yaml` — must receive updated row for `87:5` during commit phase (**flag: without this update the session is not considered truly complete**)
