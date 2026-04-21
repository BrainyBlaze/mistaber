---
name: Encoding error
about: Report a halachic encoding bug (wrong ruling, missing machloket, broken derivation)
title: "encoding(YD {siman}:{seif}): <short description>"
labels: encoding, needs-triage
assignees: ''
---

> Use this template when the Mistaber engine returns an answer that does not
> match the primary halachic source for a specific seif — wrong ruling, wrong
> madrega, missing machloket, or an xclingo derivation that reaches Torah
> via a suspect chain. For generic bugs use the Bug Report template instead.

## Location in corpus

- **Siman:** YD `__`
- **Seif:** `__`
- **Topic (if known):** ...
- **Archived corpus folder:** `mistaber/corpus/yoreh_deah/siman_<N>/seif_<M>/`

## World(s) affected

Which Kripke world(s) return the problematic result? (e.g., `mechaber`, `rema`,
`ashk_mb`, `shach`, `taz`, all worlds)

- [ ] mechaber
- [ ] rema
- [ ] shach
- [ ] taz
- [ ] ashk_mb / ashk_ah
- [ ] sefardi_yo
- [ ] other: ...

## What the engine returns

Paste the exact query and output. Include the `mistaber explain` derivation
tree if relevant.

```
$ mistaber -o ./mistaber/ontology query "..."
< output >
```

Relevant xclingo trace (if any):

```
< tree >
```

## What the primary source says

Quote the exact Shulchan Aruch / commentary line(s) with a Sefaria link, and
state the correct ruling as you read it:

- **Sefaria reference:** https://www.sefaria.org/...
- **Expected ruling:** ...
- **Expected madrega:** `d_oraita` / `d_rabanan` / `minhag` / `chumra`

## Suspected failure mode (best guess)

- [ ] Wrong predicate assignment (should be X, is Y)
- [ ] Missing `@makor` on the offending rule
- [ ] Wrong world scope (`@world(X)` vs. `scope(rule_id, Y)`)
- [ ] Missing machloket — encoding picked one side where disagreement exists
- [ ] xclingo tree reaches a scenario-fact that should not ground here
- [ ] Missing `@declare` — predicate exists in code but not registry
- [ ] Missing interpretation rule (Shach / Taz / Aruch HaShulchan override)
- [ ] Other: ...

## How to reproduce

Minimal scenario facts that reproduce the issue (inject via
`engine.analyze(..., world=...)` or a `.hll` scenario file):

```asp
food(...).
food_type(...).
mixture(...).
contains(...).
cooking_method_of(...).
```

## Reviewer signoff requested from

If a specific rabbi or subject-matter expert should weigh in, name them here;
otherwise leave blank.
