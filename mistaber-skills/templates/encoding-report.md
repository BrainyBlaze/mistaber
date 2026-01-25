# HLL Encoding Report: YD {SIMAN}:{SEIF}

**Encoded:** {TIMESTAMP}
**Status:** Pending Review

---

## Executive Summary

| Metric | Value |
|--------|-------|
| Reference | YD {SIMAN}:{SEIF} |
| Topic | {TOPIC_TITLE} |
| Rules Encoded | {N} |
| Base World Rules | {N} |
| World-Specific Rules | {N} |
| Machloket Markers | {N} |
| Worlds Covered | {WORLD_LIST} |

---

## Encoding Overview

### Statement → Rule Mapping

| Statement | Rule ID | Predicate | World | Notes |
|-----------|---------|-----------|-------|-------|
| s1 | r_{SIMAN}_{SEIF}_... | {PRED} | {WORLD} | {NOTES} |
| s2 | r_{SIMAN}_{SEIF}_... | {PRED} | {WORLD} | {NOTES} |
| ... | ... | ... | ... | ... |

### World Distribution

```
Base World (universal):     {N} rules
├── Mechaber (Sefardi):     {N} rules
│   └── sefardi_yo:         {N} rules (inherited)
├── Rema (Ashkenazi):       {N} rules
│   ├── ashk_mb:            {N} rules (inherited)
│   └── ashk_ah:            {N} rules (inherited)
└── Gra:                    {N} rules
```

---

## Base World Rules

These rules apply universally to all authorities:

```prolog
{BASE_WORLD_RULES}
```

### Rule Details

{FOR EACH BASE RULE}

#### {RULE_ID}

**Statement:** {ORIGINAL_STATEMENT}
**Predicate:** `{PREDICATE}`
**Madrega:** {LEVEL}

**Makor Chain:**
- SA YD {SIMAN}:{SEIF}
- {ADDITIONAL_SOURCES}

**Encoding:**
```prolog
rule({RULE_ID}).
makor({RULE_ID}, sa("yd:{SIMAN}:{SEIF}")).
madrega({RULE_ID}, {MADREGA}).
scope({RULE_ID}, base).

asserts(base, {PREDICATE}) :-
    {CONDITIONS}.
```

---

## Mechaber World Rules

Rules specific to the Mechaber (Sefardi) tradition:

```prolog
{MECHABER_RULES}
```

### Rule Details

{FOR EACH MECHABER RULE}

#### {RULE_ID}

**Statement:** {ORIGINAL_STATEMENT}
**Predicate:** `{PREDICATE}`

**Makor Chain:**
- SA YD {SIMAN}:{SEIF}
- Beit Yosef YD {SIMAN}
- {ADDITIONAL_SOURCES}

**Encoding:**
```prolog
rule({RULE_ID}).
makor({RULE_ID}, sa("yd:{SIMAN}:{SEIF}")).
scope({RULE_ID}, mechaber).

asserts(mechaber, {PREDICATE}) :-
    {CONDITIONS}.
```

---

## Rema World Rules

Rules specific to the Rema (Ashkenazi) tradition:

```prolog
{REMA_RULES}
```

### Overrides

{FOR EACH OVERRIDE}

#### Override: {DESCRIPTION}

**Overrides:** `{OLD_PROP}`
**New Value:** `{NEW_PROP}`
**Reason:** {REASON}

```prolog
override(rema, {OLD_PROP}, {NEW_PROP}) :-
    {CONDITIONS}.
```

### Rule Details

{FOR EACH REMA RULE}

---

## Machloket Encoding

{FOR EACH MACHLOKET}

### {TOPIC}

**Dispute Between:** {AUTH_A} vs {AUTH_B}

#### Position A: {AUTH_A}

```prolog
% {AUTH_A}'s position
asserts({AUTH_A}, {POSITION_A}) :-
    {CONDITIONS}.
```

#### Position B: {AUTH_B}

```prolog
% {AUTH_B}'s position
asserts({AUTH_B}, {POSITION_B}) :-
    {CONDITIONS}.
```

#### Machloket Marker

```prolog
machloket({TOPIC}, {AUTH_A}, {AUTH_B}, M) :-
    {CONDITIONS}.
```

---

## Pre-Compile Validation

### Syntax Check

| Check | Status |
|-------|--------|
| All rules have terminators | ✓ |
| Balanced parentheses | ✓ |
| Valid variable names | ✓ |
| Valid constant names | ✓ |

### Predicate Validation

| Predicate | Arity | Registered | Status |
|-----------|-------|------------|--------|
| issur | 3 | ✓ | Valid |
| heter | 2 | ✓ | Valid |
| sakana | 1 | ✓ | Valid |
| ... | ... | ... | ... |

### Directive Validation

| Directive | Count | Valid |
|-----------|-------|-------|
| @rule | {N} | ✓ |
| @makor | {N} | ✓ |
| @madrega | {N} | ✓ |
| @world | {N} | ✓ |

### World Consistency

| World | Exists | Accessible From |
|-------|--------|-----------------|
| base | ✓ | (root) |
| mechaber | ✓ | base |
| rema | ✓ | base |
| ... | ... | ... |

---

## World Inheritance Diagram

```mermaid
graph TD
    BASE["base<br/>{N} rules"] --> MECH["mechaber<br/>{N} rules"]
    BASE --> REMA["rema<br/>{N} rules"]
    BASE --> GRA["gra<br/>{N} rules"]
    MECH --> SEF["sefardi_yo<br/>(inherits)"]
    REMA --> ASHK_MB["ashk_mb<br/>(inherits)"]
    REMA --> ASHK_AH["ashk_ah<br/>(inherits)"]
    GRA --> ASHK_AH

    style BASE fill:#90EE90
    style MECH fill:#FFB6C1
    style REMA fill:#ADD8E6
```

---

## Output File

The encoded rules will be written to:

```
mistaber/ontology/corpus/yd_{SIMAN}/seif_{SEIF}.lp
```

### File Preview

```prolog
% mistaber/ontology/corpus/yd_{SIMAN}/seif_{SEIF}.lp
% Yoreh Deah Siman {SIMAN} Seif {SEIF}: {TOPIC}
%
% Encoded: {TIMESTAMP}
% Reviewer: [pending]
% Corpus: corpus-sources-YD-{SIMAN}-{SEIF}.yaml

% === Include dependencies ===
#include "base.lp".

% === RULE DECLARATIONS ===
{RULE_DECLARATIONS}

% === BASE WORLD RULES ===
{BASE_RULES}

% === MECHABER RULES ===
{MECHABER_RULES}

% === REMA RULES ===
{REMA_RULES}

% === MACHLOKET MARKERS ===
{MACHLOKET_MARKERS}

% === SHOW DIRECTIVES ===
#show asserts/2.
#show holds/2.
#show override/3.
#show machloket/4.
```

---

## Checkpoint Review Criteria

Please verify the following before approval:

- [ ] All atomic statements have corresponding rules
- [ ] Predicates correctly chosen and applied
- [ ] World scoping is accurate (base vs. world-specific)
- [ ] Machloket properly encoded with both positions
- [ ] Makor chain complete for all rules
- [ ] Madrega levels correct (d_oraita/d_rabanan/minhag/chumra)
- [ ] Pre-compile validation passes

---

## Approval

**Status:** ⏳ Pending Review

To approve this encoding for validation, respond with:
> "Approved" or "Encoding approved"

To request changes:
> "Needs revision: [specific feedback]"

---

*Generated by Mistaber Encoding Pipeline*
