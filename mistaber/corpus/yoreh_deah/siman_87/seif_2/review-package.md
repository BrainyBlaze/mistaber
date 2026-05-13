# Review Package: YD 87:2

**Reference:** Shulchan Arukh, Yoreh De'ah 87:2
**Reviewer session:** 35a28240-c7f5-44d8-8341-cb67d610c518
**Prior encoding session:** 687d3b39-20f1-487b-afec-b18588f75241
**Date:** 2026-05-12

---

## Executive Summary

| Metric | Value |
|--------|-------|
| Seif type | Scope-expansion meta-rule (hermeneutic) |
| New normative atoms | 0 (no new asserts()) |
| New vocabulary atoms | 10 (is_beheima_species ×3, bb_d_oraita_* ×5, chalav_source_unrestricted ×1, hermeneutic_principle_applied ×1) |
| Provenance atoms | 9 scope_expansion_source |
| Machloket | 0 (no dispute on 87:2 scope) |
| Worlds covered | base (global ground facts) |
| Complexity score | 4/10 |

### Status
- Corpus Preparation: ✅ Approved
- HLL Encoding: ✅ Approved
- Validation: ✅ Passed (13/13 QA, 32/32 tests)
- Encoding_wrong fixed: removed orphan `asserts(shach, issur(bishul, M, d_rabanan))` from `shach.hll`

---

## Source Verification

### Primary Text (SA YD 87:2)

**Hebrew:**
> גדי לאו דוקא דהוא הדין שור שה ועז ולא שנא בחלב אם לא שנא בחלב אחרת אלא שדבר הכתוב בהווה

**English:**
> "Kid" is not specific — the same rule applies to ox, sheep, and goat. It makes no difference whether it is the milk of the mother or of another [domesticated] animal. Rather, the Torah speaks of the common case.

### Three atomic claims

| ID | Type | Content |
|----|------|---------|
| s1 | DEFINITIONAL_EXPANSION | "גדי" = any kosher beheima: cow, sheep, goat |
| s2 | DEFINITIONAL_EXPANSION | "חלב אמו" = any chalav (no species-match or mother-relation required) |
| s3 | HERMENEUTIC_PRINCIPLE | דבר הכתוב בהווה — Torah speaks of the common case |

### Derivation Chain (Torah → SA)

```
Torah (Shemot 23:19, 34:26, Devarim 14:21) — "לא תבשל גדי בחלב אמו"
  ↓
Mishnah Chullin 8:1 — general BB prohibition framework
  ↓
Gemara Chullin 113b:2 (meat-side expansion)
  "כל מקום שנאמר גדי סתם אפילו פרה ורחל במשמע"
Gemara Chullin 114a (milk-side expansion, per Beur HaGra)
  ↓
Rambam, Maachalot Asurot 9:3
  "וגדי הוא כולל ולד השור ולד השה ולד העז..."
  ↓
Tur, Yoreh De'ah 87 (intro)
  ↓
SA YD 87:2 ← THIS SEIF
```

---

## Encoding Review

### seif_2.hll — key content

```prolog
% Vocabulary registration
@sort(beheima_species, classification, "Kosher beheima species per SA YD 87:2")
@enum(beheima_species, [cow, sheep, goat])
@declare(chalav_source_unrestricted, [food_category], ...)
@declare(hermeneutic_principle_applied, [rule_id, hermeneutic_principle_type], ...)
@declare(scope_expansion_source, [rule_id, source_ref], ...)
@declare(bb_d_oraita_basar_scope, [food_category], ...)
@declare(bb_d_oraita_excludes, [food_category], ...)

% Statement s1: "גדי" = any kosher beheima
is_beheima_species(cow).
is_beheima_species(sheep).
is_beheima_species(goat).
bb_d_oraita_basar_scope(beheima).
bb_d_oraita_excludes(chaya). bb_d_oraita_excludes(of). bb_d_oraita_excludes(dag).

% Statement s2: "חלב אמו" = any chalav (no source restriction)
chalav_source_unrestricted(chalav).
bb_d_oraita_chalav_scope(chalav).

% Statement s3: hermeneutic principle
hermeneutic_principle_applied(r_yd87_2_scope_expansion, dibber_hakatuv_bahoveh).

% Provenance (9 sources)
scope_expansion_source(r_yd87_2_scope_expansion, sa("yd:87:2")).
scope_expansion_source(r_yd87_2_scope_expansion, tur("yd:87")).
scope_expansion_source(r_yd87_2_scope_expansion, rambam("ma:9:3")).
scope_expansion_source(r_yd87_2_scope_expansion, gemara("chullin:113b")).
scope_expansion_source(r_yd87_2_scope_expansion, gemara("chullin:114a")).
scope_expansion_source(r_yd87_2_scope_expansion, mishnah("chullin:8:1")).
scope_expansion_source(r_yd87_2_scope_expansion, torah("shemot:23:19")).
scope_expansion_source(r_yd87_2_scope_expansion, torah("shemot:34:26")).
scope_expansion_source(r_yd87_2_scope_expansion, torah("devarim:14:21")).
```

### Statement→Predicate traceability

| Statement | Predicate | Notes |
|-----------|-----------|-------|
| s1: "גדי" = any beheima | `is_beheima_species({cow,sheep,goat})` | From Chullin 113b |
| s1: beheima in scope | `bb_d_oraita_basar_scope(beheima)` | Positive boundary |
| s1: chaya/of/dag excluded | `bb_d_oraita_excludes({chaya,of,dag})` | Negative boundary |
| s2: no species-match | `chalav_source_unrestricted(chalav)` | From Chullin 114a |
| s2: chalav in scope | `bb_d_oraita_chalav_scope(chalav)` | Positive boundary |
| s3: hermeneutic | `hermeneutic_principle_applied(r, dibber_hakatuv_bahoveh)` | Metadata only |

---

## Validation Evidence

### QA Exam (13/13 pass)
All 13 questions verified by engine. Key results:
- Q001-Q003: beheima+chalav → d_oraita, cross-species parity ✓
- Q005-Q007: chaya/of/dag correctly excluded ✓
- Q010: mechaber=rema, no machloket (atoms identical in both worlds) ✓
- Q012: tamei milk correctly returns zero atoms ✓
- Q013: mother-relation irrelevance confirmed ✓

### Tech Health (32/32 pass)
- Base suite: 19/19, path discipline: 1/1, per-seif overlay: 11/11, smoke: 1/1

### Encoding Fix Applied
`shach.hll` orphan rule removed — encoding_wrong resolved. Post-fix DSL build: SAT, 38 files.

---

## Encoding Decisions Review

| ID | Type | Question | Choice | Confidence | Status |
|----|------|----------|--------|------------|--------|
| ED-87-2-001 | event_identification | What is the legally salient event? | Meta-rule scope-expansion (declarative facts, not new asserts) | definitive | ✅ Approved |
| ED-87-2-002 | feature_selection | Which features enter the model? | beheima_species enum + chalav_source_unrestricted + hermeneutic metadata | definitive | ✅ Approved |
| ED-87-2-003 | category_assignment | Normative classification? | Definitional rule — no madrega on new atoms | definitive | ✅ Approved |
| ED-87-2-004 | boundary_case | What are the scope boundaries? | Included: beheima {cow,sheep,goat}, chalav (any kosher). Excluded: chaya/of/dag, tamei milk, mother-relation | definitive | ✅ Approved |

---

## Interactive Query Commands

```bash
# Verify beheima species coverage
mistaber --ontology mistaber/ontology query "is_beheima_species(X)" --format json

# Verify 9 source attestations
mistaber --ontology mistaber/ontology query \
  "scope_expansion_source(r_yd87_2_scope_expansion, X)" --format json

# Test boundary: chaya excluded
mistaber --ontology mistaber/ontology --format json analyze \
  .mistaber-artifacts/tests/scenario_q005_87_2.hll --world mechaber

# Test: beef+goat_milk cross-species
mistaber --ontology mistaber/ontology --format json analyze \
  .mistaber-artifacts/tests/scenario_q003_87_2.hll --world mechaber

# Test: mechaber=rema no machloket
mistaber --ontology mistaber/ontology --format json analyze \
  .mistaber-artifacts/tests/scenario_q010_87_2.hll --world mechaber
```
