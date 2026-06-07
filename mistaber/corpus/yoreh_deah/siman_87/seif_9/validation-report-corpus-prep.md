---
phase: corpus-prep
passed: true
validated_at: "2026-06-04T00:30:00Z"
validator: "encoding-validator"
items:
  - key: four_decision_types_present
    passed: true
    detail: "ED-87-9-001 (event_identification), ED-87-9-002 (feature_selection), ED-87-9-003 (category_assignment), ED-87-9-004 (boundary_case)"
  - key: min_five_notes
    passed: true
    detail: "8 session notes logged during corpus-prep phase"
  - key: sefaria_refs_logged
    passed: true
    detail: "16 source fetches logged: SA YD 87:9, Chullin 116b, Tur YD 87, Rambam MA 9:15, Taz sk7, Shach sk25, AH 87:35-38, Kaf HaChayim sk75, Rashi/Tosafot Chullin 116a, Rif Chullin 38b, plus commentary cross-references"
  - key: encoding_note_ids_cross_reference_yaml
    passed: true
    detail: "All 4 decisions referenced in corpus-report.md and encoding-decisions.yaml"
  - key: corpus_sources_yaml_exists
    passed: true
    detail: "corpus-sources.yaml: 16 sources, 0 pending"
  - key: corpus_chain_mermaid_exists
    passed: true
    detail: "corpus-chain.mermaid: Torah → Talmud → Rishonim → Acharonim → SA chain"
  - key: corpus_report_md_exists
    passed: true
    detail: "corpus-report.md: primary text, derivation chain, machloket summary, 4 encoding decisions"
findings_summary: >-
  All corpus-prep DoD items passed. 16 sources fetched and logged.
  4 encoding decisions covering all required types. Source chain complete.
---

# Validation Report — corpus-prep — YD 87:9 (Chalav Keivah)

## Sources Fetched
- Primary: SA YD 87:9 (Sefaria)
- Talmudic: Chullin 116b hilkheta, Chullin 116a Mishnah + Gemara
- Rishonim: Rif Chullin 38b, Rambam MT Maachalot Asurot 9:15, Rashi on Chullin 116a, Tosafot on Chullin 116a, Tur YD 87
- Acharonim: Taz sk7, Shach sk25, AH 87:35-38, Kaf HaChayim sk75

## Encoding Decisions (4 types)
1. **ED-87-9-001** (event_identification): Mixture presence as the salient event
2. **ED-87-9-002** (feature_selection): karush/tzalul physical state as two subtypes
3. **ED-87-9-003** (category_assignment): Isolated food_category outside mixture_has_chalav
4. **ED-87-9-004** (boundary_case): Mechaber + Rema active; Rashi/Maharshal as annotation

## Derivation Chain
Torah → Mishnah Chullin 8 → Chullin 116b → Rif/Rambam (lenient) / Rabbenu Tam (stringent) → Tur → SA + Rema → Shach/Taz
