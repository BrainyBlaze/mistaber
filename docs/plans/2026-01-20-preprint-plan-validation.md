# Academic Pre-Print Plan Validation Report

**Date:** 2026-01-20
**Validated Against:** Full codebase exploration (30 .lp files, 97 .py files, 46+ docs)

---

## Executive Summary

The implementation plan has been validated against the actual codebase. **Several critical corrections are required**, primarily in the world hierarchy diagram. The design document statistics (69 predicates, 29 sorts, 495 tests) are **confirmed accurate**.

---

## 1. CRITICAL CORRECTIONS REQUIRED

### 1.1 World Hierarchy Diagram (MAJOR FIX)

**PLAN'S DIAGRAM (INCORRECT):**
```
           base
          / | \
   mechaber rema gra
     |    \  /\   /  \
  sefardi_yo  ??  ashk_mb ashk_ah
```

**ACTUAL HIERARCHY (from codebase):**
```
                    base (Tier 1)
                   /    |    \
          mechaber    rema    gra     (Tier 2 - ALL from base)
              |         |      \  |
        sefardi_yo  ashk_mb    ashk_ah  (Tier 3)
```

**Specific Accessibility Relations:**
```prolog
% Tier 2 - All inherit from base only
accessible(mechaber, base).
accessible(rema, base).
accessible(gra, base).

% Tier 3 - Specific lineages
accessible(sefardi_yo, mechaber).     % Sefardi only
accessible(ashk_mb, rema).            % Mishnah Berurah from Rema only
accessible(ashk_ah, rema).            % Aruch Hashulchan from Rema AND Gra
accessible(ashk_ah, gra).             % MULTIPLE INHERITANCE
```

**Required TikZ Fix (for paper):**
```latex
\begin{tikzpicture}[
    node distance=1.2cm and 1.5cm,
    world/.style={circle, draw, minimum size=0.8cm, font=\footnotesize}
]
  % Tier 1
  \node[world] (base) {B};

  % Tier 2 - All from base
  \node[world, above left=1.5cm and 1cm of base] (mech) {M};
  \node[world, above=1.5cm of base] (rema) {R};
  \node[world, above right=1.5cm and 1cm of base] (gra) {G};

  % Tier 3
  \node[world, above=1.2cm of mech] (syo) {YO};
  \node[world, above=1.2cm of rema] (amb) {MB};
  \node[world, above right=1.2cm and 0.5cm of rema] (aah) {AH};

  % Tier 2 inheritance (all from base)
  \draw[->] (mech) -- (base);
  \draw[->] (rema) -- (base);
  \draw[->] (gra) -- (base);

  % Tier 3 inheritance
  \draw[->] (syo) -- (mech);
  \draw[->] (amb) -- (rema);
  \draw[->] (aah) -- (rema);
  \draw[->] (aah) -- (gra);  % Multiple inheritance
\end{tikzpicture}
```

### 1.2 Safek Predicate Signature Clarification

**PLAN shows:**
```prolog
safek(P, W, Level, Source, Reason)
```

**ACTUAL implementation (from safek.lp):**
```prolog
safek(forbidden, W, Act, F, Ctx)
```

Where:
- Arg 1: Status type (`forbidden`)
- Arg 2: World
- Arg 3: Action (achiila, bishul, hanaah)
- Arg 4: Food/Mixture
- Arg 5: Context (ctx_normal, ctx_hefsed, ctx_shaat_hadchak)

**Correction needed:** Update safek/5 signature description in paper.

### 1.3 Kripke Semantics Predicate Names

**PLAN uses:**
- `inherits(W, W_parent)`

**ACTUAL codebase uses:**
- `accessible(W_child, W_parent)` - Primary predicate
- `accessible_transitive(W1, W2)` - Transitive closure

**Correction needed:** Use `accessible/2` consistently in paper examples.

---

## 2. CONFIRMED ACCURATE

### 2.1 Predicate and Sort Counts ✓
- **69 predicates** - CONFIRMED
- **29 sorts** - CONFIRMED
- **12 enumeration categories** - CONFIRMED

### 2.2 Test Coverage ✓
- **495 tests total** - CONFIRMED
- **493 passing** - CONFIRMED
- **2 skipped** - CONFIRMED

### 2.3 World Names ✓
All 7 worlds confirmed:
- base, mechaber, rema, gra, ashk_mb, ashk_ah, sefardi_yo

### 2.4 Commentators ✓
- Shach - CONFIRMED in `/mistaber/ontology/interpretations/shach.lp`
- Taz - CONFIRMED in `/mistaber/ontology/interpretations/taz.lp`

### 2.5 Interpretation Layer Predicates ✓
- `adds_condition/3` - CONFIRMED
- `removes_condition/3` - CONFIRMED
- `expands_scope/3` - CONFIRMED

### 2.6 Engine Class Name ✓
- **HsrsEngine** (NOT MistaberEngine) - CONFIRMED in `/mistaber/engine/engine.py`

### 2.7 Compiler Pipeline ✓
- Parser → Normalizer → TypeChecker → Emitter - CONFIRMED

### 2.8 CLI Commands ✓
- query, compare, analyze, explain, machloket - ALL CONFIRMED

---

## 3. CASE STUDY VERIFICATION

### 3.1 Beheima + Chalav (Universal D'Oraita) ✓

**Test file:** `tests/integration/test_basar_bechalav.py::test_beheima_and_chalav_forbidden_doraita`

**Verified behavior:**
- All worlds derive `issur(achiila, M, d_oraita)` for beheima+chalav
- All three actions (achiila, bishul, hanaah) forbidden d'oraita

### 3.2 Dag + Chalav (Machloket) ✓

**Test file:** `tests/integration/test_basar_bechalav.py::test_fish_and_dairy_machloket`

**Verified machloket:**
- **Mechaber:** `issur(achiila, M, sakana)` - Forbidden due to health danger
- **Rema/GRA/Ashkenazi:** `heter(achiila, M)` - Permitted
- **sefardi_yo:** Inherits Mechaber's sakana ruling
- **ashk_mb, ashk_ah:** Inherit Rema's heter ruling

### 3.3 Safek Resolution ✓

**Verified policies:**
```prolog
% Standard (base, rema, ashk_ah, sefardi_yo)
safek_policy(W, d_oraita, l_chumra).   % Stringent on Torah
safek_policy(W, d_rabanan, l_kula).    % Lenient on Rabbinic

% Stricter (gra, ashk_mb)
safek_policy(gra, d_rabanan, l_chumra).    % GRA stricter
safek_policy(ashk_mb, d_rabanan, l_chumra). % MB stricter
```

### 3.4 Interpretation Layer (Shach) ✓

**From `/mistaber/ontology/interpretations/shach.lp`:**
```prolog
adds_condition(shach, r_bb_dag_sakana, cooked_together).
```

Shach adds condition that Mechaber's sakana ruling only applies when fish and dairy are cooked together, not merely mixed.

---

## 4. ADDITIONAL FACTS FOR PAPER

### 4.1 Actual Food Categories (10 values)
```prolog
food_category(maakhal).   % All food (root)
food_category(basar).     % Meat
food_category(chalav).    % Dairy
food_category(parve).     % Neutral
food_category(beheima).   % Domesticated animal
food_category(chaya).     % Wild animal
food_category(of).        % Poultry
food_category(dag).       % Fish
food_category(mashkeh).   % Liquid
food_category(tavlin).    % Spice
```

### 4.2 Actual Status Modalities (6 values)
```prolog
status(assur).     % Forbidden
status(mutar).     % Permitted
status(chiyuv).    % Obligation
status(reshut).    % Optional
status(mitzvah).   % Meritorious
status(sakanah).   % Health danger
```

### 4.3 Actual Action Types (3 values)
```prolog
action_type(achiila).  % Eating
action_type(bishul).   % Cooking
action_type(hanaah).   % Benefit/enjoyment
```

### 4.4 Actual Issur Types (5 values)
```prolog
issur_type(achiila).   % Eating prohibition
issur_type(hanaah).    % Benefit prohibition
issur_type(bishul).    % Cooking prohibition
issur_type(taarovet).  % Mixture prohibition
issur_type(kli).       % Vessel prohibition
```

### 4.5 Actual Temperature States (3 values)
```prolog
temp_status(tzonen).    % Cold
temp_status(cham).      % Warm
temp_status(roteiach).  % Boiling
```

### 4.6 Actual Kli (Vessel) States (3 values)
```prolog
kli_status(kli_rishon).   % First vessel
kli_status(kli_sheni).    % Second vessel
kli_status(kli_shlishi).  % Third vessel
```

### 4.7 Actual Shiur Types (4 values)
```prolog
shiur_type(k_zayit).     % Olive volume
shiur_type(k_beitza).    % Egg volume
shiur_type(shishim).     % 1:60 ratio
shiur_type(noten_taam).  % Taste threshold
```

### 4.8 Actual Context Types (3 values)
```prolog
context_type(ctx_normal).        % Normal circumstances
context_type(ctx_hefsed).        % Financial loss
context_type(ctx_shaat_hadchak). % Emergency
```

---

## 5. TRUTH PROPAGATION RULES (Exact from codebase)

```prolog
% Local assertions hold in their world
holds(Prop, W) :-
    asserts(W, Prop),
    world(W).

% Inherit from accessible (parent) worlds
holds(Prop, W_child) :-
    accessible(W_child, W_parent),
    holds(Prop, W_parent),
    not overridden(Prop, W_child).

% Override mechanism
overridden(Prop, W) :-
    override(W, Prop, _).
```

---

## 6. SUMMARY OF REQUIRED CHANGES

| Location | Issue | Fix |
|----------|-------|-----|
| Section 2 TikZ diagram | Wrong inheritance arrows | Use correct DAG from Section 1.1 |
| Section 4.4 TikZ diagram | Same issue | Use correct DAG |
| Appendix B TikZ diagram | Same issue | Use correct DAG |
| Section 4.4 code examples | Uses `inherits/2` | Change to `accessible/2` |
| Section 4.6 safek/5 | Wrong signature shown | Use actual: `safek(Status, W, Act, Food, Ctx)` |

---

## 7. GOLD TEST FILES FOR CASE STUDIES

For concrete examples with real output:

1. **Universal Agreement:** `tests/integration/test_basar_bechalav.py::test_beheima_and_chalav_forbidden_doraita`

2. **Machloket Example:** `tests/integration/test_basar_bechalav.py::test_fish_and_dairy_machloket`

3. **Override Mechanism:** `tests/integration/test_basar_bechalav.py::TestKripkeSemantics::test_override_mechanism_works`

4. **Full Pipeline:** `tests/integration/test_gold_scenario.py::TestEndToEndPipeline::test_basar_bechalav_complete_pipeline`

---

## Validation Complete

**Status:** Ready for plan update
**Critical fixes:** 1 (world hierarchy diagram)
**Minor fixes:** 2 (predicate names, safek signature)
**Confirmed accurate:** All statistics, all API names, all case studies
