# Derivation Chain Patterns

Common patterns for building complete makor (source) chains from Shulchan Aruch to Torah.

## Standard Chain Structure

A complete derivation chain follows this hierarchy:

```
LEVEL 0: Shulchan Aruch (SA/Rema)
    │
LEVEL 1: Tur (Arba'ah Turim)
    │
LEVEL 2: Rambam (Mishneh Torah) / Rif / Rosh
    │
LEVEL 3: Talmud Bavli (Gemara)
    │
LEVEL 4: Mishnah
    │
LEVEL 5: Torah (Written Law)
```

## Pattern 1: Direct Torah Chain

For d'oraita prohibitions that trace directly to a Torah verse.

**Example: Basar Bechalav (Meat and Milk)**

```mermaid
graph TD
    SA["SA YD 87:1<br/>בשר בחלב אסור"] --> TUR["Tur YD 87<br/>איסור בישול"]
    TUR --> RAMBAM["Rambam MA 9:1<br/>לא תבשל גדי"]
    RAMBAM --> GEM["Chullin 104b<br/>שלש פעמים נאמר"]
    GEM --> MISH["Chullin 8:1<br/>כל הבשר"]
    MISH --> TORAH1["Shemot 23:19<br/>לא תבשל גדי"]
    MISH --> TORAH2["Shemot 34:26<br/>לא תבשל גדי"]
    MISH --> TORAH3["Devarim 14:21<br/>לא תבשל גדי"]
```

**Key Characteristics:**
- Multiple Torah verses (repeated prohibition)
- Gemara derives three prohibitions from three verses
- Clear d'oraita status

**ASP Encoding:**
```prolog
makor(r_bb_beheima_achiila, sa("yd:87:1")).
makor(r_bb_beheima_achiila, tur("yd:87")).
makor(r_bb_beheima_achiila, rambam("maachalot:9:1")).
makor(r_bb_beheima_achiila, gemara("chullin:104b")).
makor(r_bb_beheima_achiila, mishnah("chullin:8:1")).
makor(r_bb_beheima_achiila, torah("shemot:23:19")).
```

## Pattern 2: Rabbinic Extension Chain

For d'rabanan extensions of Torah law.

**Example: Poultry with Milk (Of Bechalav)**

```mermaid
graph TD
    SA["SA YD 87:3<br/>עוף בחלב דרבנן"] --> TUR["Tur YD 87<br/>בשר עוף"]
    TUR --> RAMBAM["Rambam MA 9:4<br/>בשר עוף וחיה"]
    RAMBAM --> GEM["Chullin 104b<br/>גזירה אטו בהמה"]
    GEM --> MISH["Chullin 8:4<br/>עוף עולה"]
    MISH --> TAKANA["Rabbinic Decree<br/>סייג לתורה"]
```

**Key Characteristics:**
- Ends at rabbinic decree (not Torah verse)
- Gemara provides reasoning: "gezeira" (protective decree)
- Clear d'rabanan status

**ASP Encoding:**
```prolog
makor(r_bb_of_achiila, sa("yd:87:3")).
makor(r_bb_of_achiila, tur("yd:87")).
makor(r_bb_of_achiila, rambam("maachalot:9:4")).
makor(r_bb_of_achiila, gemara("chullin:104b")).
makor(r_bb_of_achiila, takana("chazal")).
madrega(r_bb_of_achiila, d_rabanan).
```

## Pattern 3: Machloket Chain

When poskim disagree, each position has its own chain.

**Example: Fish with Dairy (Dag Bechalav)**

```mermaid
graph TD
    subgraph Mechaber
        SA_M["SA YD 87:3<br/>(Beit Yosef)<br/>דג בחלב סכנה"] --> BY["Beit Yosef<br/>citing medical sources"]
        BY --> MED["Medical Authorities<br/>סכנה"]
    end

    subgraph Rema
        SA_R["Rema gloss YD 87:3<br/>דג בחלב מותר"] --> TAZ_R["Taz YD 87:3<br/>אין סכנה"]
        TAZ_R --> SHACH_R["Shach YD 87:5<br/>כן נהגו"]
        SHACH_R --> MINHAG["Ashkenazi Practice<br/>מנהג"]
    end
```

**Key Characteristics:**
- Two separate chains for opposing positions
- Different termination points (medical vs. minhag)
- Requires machloket/4 predicate

**ASP Encoding:**
```prolog
% Mechaber's position
makor(r_bb_dag_sakana_mechaber, sa("yd:87:3")).
makor(r_bb_dag_sakana_mechaber, beit_yosef("yd:87")).
asserts(mechaber, sakana(M)) :- is_dag_chalav_mixture(M).

% Rema's position
makor(r_dag_mutar_rema, rema("yd:87:3")).
makor(r_dag_mutar_rema, taz("yd:87:3")).
makor(r_dag_mutar_rema, shach("yd:87:5")).
asserts(rema, heter(achiila, M)) :- is_dag_chalav_mixture(M).

% Machloket marker
machloket(dag_chalav, mechaber, rema, M) :- is_dag_chalav_mixture(M).
```

## Pattern 4: Minhag Chain

For practices based on custom rather than explicit textual law.

**Example: Waiting Between Meat and Dairy**

```mermaid
graph TD
    SA["SA YD 89:1<br/>להמתין שש שעות"] --> TUR["Tur YD 89<br/>מנהג ספרד"]
    TUR --> RAMBAM["Rambam MA 9:28<br/>עד סעודה אחרת"]
    RAMBAM --> GEM["Chullin 105a<br/>מר עוקבא"]
    GEM --> MINHAG["Personal Practice<br/>→ Minhag"]
```

**Key Characteristics:**
- Traces to personal practice of an Amora
- Became binding minhag over time
- Different communities developed different practices

**ASP Encoding:**
```prolog
makor(r_waiting_6_hours, sa("yd:89:1")).
makor(r_waiting_6_hours, tur("yd:89")).
makor(r_waiting_6_hours, rambam("maachalot:9:28")).
makor(r_waiting_6_hours, gemara("chullin:105a")).
madrega(r_waiting_6_hours, minhag).
```

## Pattern 5: Interpretive Chain

When commentators modify the base ruling.

**Example: Shach's Qualification**

```mermaid
graph TD
    SA["SA YD 88:1<br/>Base ruling"] --> SHACH["Shach sk 1<br/>בדיעבד מותר"]
    SHACH --> REMA["Rema elsewhere<br/>supporting lenient view"]
    REMA --> EARLIER["Earlier Acharonim<br/>precedent"]
```

**Key Characteristics:**
- Interpretation layer modifies base rule
- Creates context-dependent ruling (lechatchila vs. bedieved)
- Recorded in interpretation layer

**ASP Encoding:**
```prolog
% Base rule
asserts(base, issur(achiila, M, D)) :- condition(M).

% Shach's interpretation (bedieved permit)
% NOTE: Topic-based rule naming (r_{topic}_{specific})
interpretation(shach, base, r_bb_achiila, context(bedieved), heter).
makor(shach_interpretation_bb, shach("yd:88:1")).
```

## Pattern 6: Split Authority Chain

When SA and Rema represent Sefardi/Ashkenazi split.

```mermaid
graph TD
    subgraph Mechaber_Path
        SA["SA (Mechaber)"] --> RAMBAM["Rambam<br/>Sefardi tradition"]
        RAMBAM --> RIF["Rif"]
    end

    subgraph Rema_Path
        REMA["Rema gloss"] --> ROSH["Rosh<br/>Ashkenazi tradition"]
        ROSH --> TOSAFOT["Tosafot"]
    end

    SA --> BASE["Common Talmudic source"]
    REMA --> BASE
```

**Key Characteristics:**
- Same Talmudic source
- Different Rishonim interpretations
- Regional practice differences

## Chain Completeness Rules

### Required Elements for D'oraita

1. Torah verse (explicit or asmachta)
2. Talmudic discussion
3. At least one Rishon
4. Shulchan Aruch ruling

### Required Elements for D'rabanan

1. Rabbinic source (Mishnah or Gemara decree)
2. At least one Rishon
3. Shulchan Aruch ruling

### Required Elements for Minhag

1. Historical practice source
2. Regional acceptance evidence
3. Shulchan Aruch or Rema recording

## Loop Detection

Circular references can occur when:
- Text A cites Text B
- Text B cites Text A

**Detection Algorithm:**
```python
def build_chain(ref, visited=set()):
    if ref in visited:
        return {"loop": True, "loop_ref": ref}

    visited.add(ref)
    links = get_source_links(ref)

    for link in links:
        child_chain = build_chain(link, visited.copy())
        if child_chain.get("loop"):
            return child_chain

    return {"chain": links, "visited": visited}
```

**When Loop Detected:**
1. Document the loop in corpus-questions.yaml
2. Flag for human review
3. Request decision on which direction to follow

## Missing Chain Handling

When derivation chain is incomplete:

**Option 1: Explicit Gap**
```prolog
% Document the gap
makor(r_rule_id, sa("yd:88:1")).
makor(r_rule_id, unknown_source).
chain_incomplete(r_rule_id, "Cannot trace beyond Tur").
```

**Option 2: Research Question**
```yaml
questions:
  - id: q_chain_gap
    type: RESEARCH
    question: "Cannot find Talmudic source for SA YD 88:5. What is the derivation?"
    context: "Tur cites 'yeish omrim' without attribution"
```

## Chain Verification Checklist

- [ ] Chain reaches Torah/Takana/Minhag source
- [ ] Each level is properly linked
- [ ] No circular references
- [ ] Machloket positions have separate chains
- [ ] Gaps are documented
- [ ] Madrega (d'oraita/d'rabanan/minhag) is consistent with chain
