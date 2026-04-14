# Review Package — Shulchan Arukh, Yoreh De'ah 87:2

**Topic:** Scope expansion of "kid" and "mother's milk" in the basar bechalav prohibition
**Session:** 687d3b39-20f1-487b-afec-b18588f75241
**Date:** 2026-04-14
**Phase:** 4 (review)

---

## 1. Executive Summary

### Encoding Metrics

| Metric                  | Value                                                  |
|-------------------------|--------------------------------------------------------|
| Statements encoded      | 3 (s1 beheima-expansion, s2 chalav-expansion, s3 hermeneutic) |
| Total facts             | 19 (9 category/boundary + 1 hermeneutic + 9 provenance) |
| `@rule`/`@madrega` blocks | 0 (definitional; inherits d_oraita from 87:1)        |
| New sorts               | 2 (`beheima_species`, `hermeneutic_principle_type`)    |
| New enums               | 2 (cow/sheep/goat; dibber_hakatuv_bahoveh)             |
| New predicates          | 7                                                      |
| Worlds involved         | `base` (only)                                          |
| Machloket count         | 0                                                      |
| Complexity score        | 4/10                                                   |

### Pipeline Status

- ✅ **Phase 1 — corpus-prep:** approved
- ✅ **Phase 2 — hll-encode:** approved
- ✅ **Phase 3 — validate:** approved (15/15 pytest pass, regression 706/707 — 1 unrelated pre-existing)
- 🟡 **Phase 4 — review:** in progress (this document)

### Key Decisions (summary)

1. **ED-87-2-001** (event_identification): Model as meta-rule scope-expansion — declarative facts only, no new `asserts()`.
2. **ED-87-2-002** (feature_selection): `beheima_species` enum + `chalav_source_independent` + hermeneutic metadata; exclude age/offspring modeling.
3. **ED-87-2-003** (category_assignment): Definitional rule (no madrega on new atoms); inherits d_oraita from 87:1.
4. **ED-87-2-004** (boundary_case): IN `beheima × any-chalav`; OUT `chaya/of/dag` (→ 87:3), `chalav tamei`, mother-relation.

### Honest note on semantic role

Per ED-87-2-001 and reviewer Option A (Phase 3): `seif_2.hll` is a **metadata layer**. The actual d_oraita classification lives in `yd_87/base.hll` (written during seif 1) and does not consume `seif_2` predicates. Three meta-consistency tests (Part 3 of pytest) cross-check that `seif_2`'s declared scope/exclusions match `base.hll`'s actual behavior, surfacing any future drift.

---

## 2. Source Verification

### 2.1 Primary Hebrew Text (Ashlei Ravrevei, Lemberg 1888)

> גדי לאו דוקא דהוא הדין שור שה ועז ולא שנא בחלב אם לא שנא בחלב אחרת אלא שדבר הכתוב בהווה:

Inline commentators in the printed text:
- **Be'er HaGolah** anchors "גדי לאו דוקא" → points to Mishnah/Gemara Chullin 113.
- **Beur HaGra** anchors "ולא שנא" → points to Chullin 114a.

### 2.2 English Translations

| Version                                | Text |
|----------------------------------------|------|
| Sefaria Community Translation          | "[The word] 'kid' is not specific, it is the same rule with ox, sheep and goat. There is no difference if it is the milk of the mother, or of another [domesticated] animal. Rather, the verse refers to the common case." |
| Ritual of Judaism (1898, Pavly/Neviasky) | "The biblical term 'kid' should not be taken literally; it includes under this expression also an ox, a lamb, and a goat; likewise, there is no difference between the mother's milk of the animal and other milk; the Scripture simply speaks of what happens most frequently." |

### 2.3 Semantic Decomposition

| ID | Type                    | Content (translated)                                                                 |
|----|-------------------------|--------------------------------------------------------------------------------------|
| s1 | DEFINITIONAL_EXPANSION  | "kid" → any kosher beheima (cow/sheep/goat).                                         |
| s2 | DEFINITIONAL_EXPANSION  | "mother's milk" → any chalav (no species-match, no mother-relation).                |
| s3 | HERMENEUTIC_PRINCIPLE   | "דבר הכתוב בהווה" — the verse speaks of the common case.                             |

### 2.4 Derivation Chain

```
Torah (Shemot 23:19 = 34:26 = Devarim 14:21) "לא תבשל גדי בחלב אמו"
    ↓
Mishnah Chullin 8:1 "כל הבשר אסור לבשל בחלב, חוץ מבשר דגים וחגבים"
    ↓
Gemara Chullin 113b:2  "כל מקום שנאמר גדי סתם אפילו פרה ורחל במשמע"
  (proof-text: Bereishit 27:16 "גדיי העזים" — needs qualifier)
Gemara Chullin 114a    (milk-side expansion, cited by Beur HaGra on SA YD 87:4)
    ↓
Rambam, Maachalot Asurot 9:3
  "וגדי הוא כולל ולד השור ולד השה ולד העז ... ולא נאמר גדי בחלב אמו אלא שדיבר הכתוב בהווה"
    ↓
Tur, Yoreh De'ah 87 (intro) — parallel phrasing
    ↓
Shulchan Arukh, Yoreh De'ah 87:2 ← THIS SEIF
```

### 2.5 Commentary Excerpts

#### Be'er HaGolah (on SA YD 87:3 in Sefaria, actually anchors to 87:2's "גדי לאו דוקא")

> משנה וגמ' שם דף קי"ג

*Classification: SOURCE_CITATION — Mishnah & Gemara Chullin 113.*

#### Beur HaGra (on SA YD 87:4 in Sefaria, actually anchors to 87:2's "ולא שנא")

> ול"ש כו'. קי"ד א'

*Classification: SOURCE_CITATION — Chullin 114a.*

#### Shach / Taz

Sefaria's "Shach on 87:2" / "Taz on 87:2" do not comment on seif 87:2 itself — their sk numbers are internal to the Shach/Taz and land on other SA seifim. Specifically:
- Shach sk 1 is on SA 87:1 (bishul vs. kavush/maliach).
- Shach sk 2 quotes seif 87:3's lemma (chicken+milk d_rabanan).
- Taz sk 1 is on SA 87:1 (Rashal vs. Rambam on hanaah).
- Taz sk 2 is on SA 87:3.

There is **no independent Shach/Taz comment on 87:2**. Universal acceptance; the Gemara itself is the "commentary."

### 2.6 Rema

**No Rema gloss on SA YD 87:2.** Universally accepted scope rule.

---

## 3. Encoding Review

### 3.1 Source File

`mistaber/dsl/corpus/yd_87/seif_2.hll` (compiled clean, no warnings):

```hll
% Statement s1 — beheima expansion
@encoding_note("ED-87-2-002 + ED-87-2-004: beheima_species enumeration {cow, sheep, goat} ...")
is_beheima_species(cow).
is_beheima_species(sheep).
is_beheima_species(goat).

bb_d_oraita_basar_scope(beheima).
bb_d_oraita_excludes(chaya).
bb_d_oraita_excludes(of).
bb_d_oraita_excludes(dag).

% Statement s2 — chalav expansion
@encoding_note("ED-87-2-002 + ED-87-2-004: chalav_source_unrestricted(chalav) ...")
chalav_source_unrestricted(chalav).
bb_d_oraita_chalav_scope(chalav).

% Statement s3 — hermeneutic principle
@encoding_note("ED-87-2-001: The Torah's use of 'גדי' and 'חלב אמו' ... principle 'דבר הכתוב בהווה' ...")
hermeneutic_principle_applied(r_yd87_2_scope_expansion, dibber_hakatuv_bahoveh).

% Provenance — 9 sources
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

### 3.2 Statement → Fact Traceability

| Statement | Predicates                                                                      | World |
|-----------|----------------------------------------------------------------------------------|-------|
| s1        | `is_beheima_species/1`, `bb_d_oraita_basar_scope/1`, `bb_d_oraita_excludes/1`   | base  |
| s2        | `chalav_source_unrestricted/1`, `bb_d_oraita_chalav_scope/1`                    | base  |
| s3        | `hermeneutic_principle_applied/2`                                               | base  |
| (meta)    | `scope_expansion_source/2` × 9                                                  | base  |

### 3.3 World Inheritance (no world-specific rules here)

```
┌──────────────────────────────────┐
│ base (seif_2 facts live here)    │
└─────────────┬────────────────────┘
              │ accessible
 ┌────────────┼────────────┐
 ▼            ▼            ▼
mechaber     rema        gra  ...    (all inherit; no override needed)
```

### 3.4 Integration with 87:1

The existing `yd_87/base.hll` rule already absorbs 87:2's scope:

```prolog
% From yd_87/base.hll (seif 1):
is_beheima_chalav_mixture(M) :-
    mixture_has_basar(M, beheima),   % fires on ANY beheima-category food
    mixture_has_chalav(M).            % fires on ANY chalav

basar_chalav_madrega(M, d_oraita) :-
    is_beheima_chalav_mixture(M).
```

Seif_2 does not rewrite this; it **documents** the widened scope and provides inspectable metadata.

---

## 4. Validation Evidence

### 4.1 Compilation

- `python -m mistaber.dsl.build` → ✅ SAT, 28 files, 269 predicates, 0 warnings, 0 errors.
- `base.yaml` updated with 7 new predicates + 2 new sorts + 2 new enums.

### 4.2 Pytest Suite (`.mistaber-artifacts/tests/test_yd_87_2.py`)

```
15 passed in 4.90s
```

| Part | Tests | Purpose |
|------|------:|---------|
| Part 1 — declarative facts | 6 | Verify new predicates are queryable and correct |
| Part 2 — integration scenarios | 6 | Verify base.hll behavior is consistent with 87:2 (positive beheima+chalav, s2 parity, 3 boundary cases, xclingo trace) |
| Part 3 — meta-consistency | 3 | Cross-check declared scope/exclusions against actual base.hll classification |

### 4.3 Sample Engine Queries

```python
>>> engine.query("is_beheima_species(X)")
[{'X': 'cow'}, {'X': 'sheep'}, {'X': 'goat'}]

>>> engine.query("bb_d_oraita_excludes(X)")
[{'X': 'chaya'}, {'X': 'of'}, {'X': 'dag'}]

>>> engine.query("hermeneutic_principle_applied(R, P)")
[{'R': 'r_yd87_2_scope_expansion', 'P': 'dibber_hakatuv_bahoveh'}]

# Integration (category-only facts):
>>> facts = ("food(basar_item). food_type(basar_item, beheima). "
...          "food(chalav_item). food_type(chalav_item, chalav). "
...          "mixture(m1). contains(m1, basar_item). contains(m1, chalav_item).")
>>> r = engine.analyze(facts, world='mechaber')
>>> [a for a in map(str, r['atoms']) if 'asserts(mechaber' in a][:3]
['asserts(mechaber,issur(achiila,m1,d_oraita))',
 'asserts(mechaber,issur(bishul,m1,d_oraita))',
 'asserts(mechaber,issur(hanaah,m1,d_oraita))']
```

### 4.4 Regression Suite

- `tests/` — 706 passed, 1 failed.
- Failed test: `tests/engine/test_asprin.py::TestEngineQueryPreferred::test_query_preferred_uses_asprin_when_available`.
  - **Unrelated** to 87:2 (pre-existing on clean main; verified via `git stash` re-run).

---

## 5. Questions & Concerns

### 5.1 Open Questions (from corpus-prep)

**None open.** All 4 encoding decisions were definitive. No "probable" or "debatable" items raised during corpus prep or encoding.

### 5.2 Known Limitations

1. **tamei-milk boundary** (ED-87-2-004): Documented in `@encoding_note` only — not implemented as a predicate, because existing ontology lacks a general `kashrut_status(F, tahor|tamei)` category. Will surface naturally when 87:3 or later seif encodes tamei/tahor. **Reviewer clarification (Phase 4):** tamei meat/milk being outside BB d_oraita scope does NOT mean permitted — it falls under a **different issur family** (ma'achalot asurot / tumah), which is itself d_oraita. 87:2 draws the BB-scope boundary only; it does not adjudicate what other issur families apply. This nuance is now reflected in `seif_2.hll`'s `@encoding_note` and in `encoding-decisions.yaml` as `reviewer_note` on ED-87-2-004.
2. **Semantic role of seif_2**: Pure metadata (Option A). Does not drive classification; classification lives in 87:1's `base.hll`. Part 3 tests guard against drift. Explicitly chosen over Option B (rewiring base.hll).

### 5.3 Recommended Follow-Up

- When encoding **SA YD 87:3** (d_rabanan regime for chaya/of/dag), use `bb_d_oraita_excludes/1` as the input category filter — this is the intended entry point for 87:3.
- Consider (later, separately) introducing a `kashrut_status/2` predicate to implement the tamei-milk boundary explicitly.

---

## 6. Encoding Decisions Review Table

| ID          | Type                  | Choice                                                       | Confidence   | Status (awaiting) |
|-------------|-----------------------|--------------------------------------------------------------|--------------|-------------------|
| ED-87-2-001 | event_identification  | Meta-rule scope-expansion (declarative, no new asserts)      | definitive   | pending reviewer  |
| ED-87-2-002 | feature_selection     | beheima_species enum + chalav_source_independent + metadata  | definitive   | pending reviewer  |
| ED-87-2-003 | category_assignment   | Definitional (no madrega on new atoms)                       | definitive   | pending reviewer  |
| ED-87-2-004 | boundary_case         | IN beheima × any-chalav; OUT chaya/of/dag, chalav tamei, mother-relation | definitive | approved w/ reviewer note  |

Full decision records with alternatives and rationale: `encoding-decisions-YD-87-2.yaml`.

---

## 7. Checklists

### 7.1 Halachic Accuracy Checklist

1. Primary ruling accurately captured (meta-rule expands "kid" → any beheima; "mother's milk" → any chalav; principle דבר הכתוב בהווה)
2. All statements from the source captured (s1, s2, s3 — all three)
3. Scope matches halacha — only beheima×chalav is d_oraita; chaya/of/dag/tamei are excluded here and handled in 87:3
4. No madrega on new atoms (correct: 87:2 is definitional; d_oraita level inherited from 87:1)
5. Makor chain is accurate and complete (9 sources, from Torah to SA, including both Chullin 113b and 114a)
6. Machloket handling (no machloket exists — correctly encoded as 0)
7. Rema absence handled (no Rema gloss on 87:2 — correctly encoded as 0 Rema-scoped facts)

### 7.2 Technical Accuracy Checklist

1. Predicates used correctly per registry (all 7 new predicates `@declare`d with hebrew+english; `food_category`, `rule_id`, `source_ref` reused from schema)
2. Variables / NAF — no NAF used (definitional file); no unsafe vars
3. World inheritance — all facts in `base` (no world-specific rules needed); will be accessible from mechaber/rema/etc. via existing Kripke accessibility
4. Override mechanism — not used (intentionally; no machloket)
5. Style — follows project conventions; topic-based rule ID `r_yd87_2_scope_expansion`
6. Vocabulary directives — 2 `@sort`, 2 `@enum`, 7 `@declare`, 5 `@encoding_note`
7. Build clean — `python -m mistaber.dsl.build` produces 0 warnings

---

## 8. Interactive Testing (for reviewer)

```bash
# Verify scope expansion is queryable
mistaber --ontology ./mistaber/ontology query "is_beheima_species(X)"
# → cow, sheep, goat

mistaber --ontology ./mistaber/ontology query "bb_d_oraita_excludes(X)"
# → chaya, of, dag

# Verify integration: category-only facts trigger d_oraita in mechaber
mistaber --ontology ./mistaber/ontology analyze "food(a). food_type(a, beheima). food(b). food_type(b, chalav). mixture(m). contains(m, a). contains(m, b)." --world mechaber
# → asserts(mechaber, issur(achiila, m, d_oraita))
#   asserts(mechaber, issur(bishul,  m, d_oraita))
#   asserts(mechaber, issur(hanaah,  m, d_oraita))

# Verify boundary: chaya + chalav NOT in d_oraita BB
mistaber --ontology ./mistaber/ontology analyze "food(a). food_type(a, chaya). food(b). food_type(b, chalav). mixture(m). contains(m, a). contains(m, b)." --world mechaber
# → is_chaya_chalav_mixture(m) present; is_beheima_chalav_mixture(m) absent
```

---

## 9. Artifacts Index

| Path                                                                    | Purpose                 |
|-------------------------------------------------------------------------|-------------------------|
| `mistaber/dsl/corpus/yd_87/seif_2.hll`                                  | HLL source              |
| `mistaber/ontology/corpus/yd_87/seif_2.lp`                              | Compiled ASP            |
| `.mistaber-artifacts/corpus-report-YD-87-2.md`                          | Corpus report           |
| `.mistaber-artifacts/corpus-sources-YD-87-2.yaml`                       | Machine-readable sources|
| `.mistaber-artifacts/corpus-chain-YD-87-2.mermaid`                      | Derivation diagram      |
| `.mistaber-artifacts/encoding-decisions-YD-87-2.yaml`                   | 4 decisions w/ alternatives |
| `.mistaber-artifacts/encoding-report-YD-87-2.md`                        | Encoding report         |
| `.mistaber-artifacts/encoding-mapping-YD-87-2.yaml`                     | Statement→rule mapping  |
| `.mistaber-artifacts/validation-report-YD-87-2.md`                      | Validation report       |
| `.mistaber-artifacts/validation-results-YD-87-2.yaml`                   | Validation YAML         |
| `.mistaber-artifacts/tests/scenario_pos_87_2.hll`                       | Positive HLL scenario   |
| `.mistaber-artifacts/tests/scenario_neg_87_2.hll`                       | Negative HLL scenario   |
| `.mistaber-artifacts/tests/test_yd_87_2.py`                             | 15 pytest cases         |
| `.mistaber-artifacts/review-package-YD-87-2.md`                         | This document           |

---

## 10. Ready for Commit

All DoD items for phases 1–3 passed. Awaiting reviewer's final approval of the 7 halachic + 7 technical + 4 encoding-decision items → then Phase 5 (commit).
