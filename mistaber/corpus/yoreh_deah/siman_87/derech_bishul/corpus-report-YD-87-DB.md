# Corpus Report: YD 87 — Derech Bishul (דרך בישול)

## Target
Conceptual encoding of "derech bishul" as a condition for de-oraita status of basar bechalav.
Not a single seif, but a cross-cutting concept affecting YD 87:1 and related rules.

## Primary Sources

### Gemara
| Reference | Content | Role |
|-----------|---------|------|
| Chullin 108a:5 | **דרך בישול אסרה תורה** (Rava) | Negative boundary — limits limud from BB. Blocks Abaye's taamo ke-ikaro derivation. |
| Chullin 115b:6 | Three "lo tevashel" — Beit R' Yishmael | Structural: achiila expressed in lashon bishul |
| Sanhedrin 4b:16 | **דרך בישול אסרה תורה** (Rav Acha b. Rav Ika) | Different context: why chalav (milk), not chelev (fat) — bishul is in liquid |
| Yerushalmi Nedarim 6:1:4 | Be'ayot on meusshan, chamei tverya, metugan, bishulei goyim, shabbat, bb | **4 unresolved questions** on smoking as bishul |

### Rishonim
| Reference | Content | Role |
|-----------|---------|------|
| Rashba, Torat HaBayit HaAroch 3:4:1 | **דבר תורה אין בשר בחלב אסור אלא דרך בישול** + כלי שני boundary + gezera shema ya'ale | First positive formulation + specific de-rabanan mechanism with ta'am |
| Rambam, Ma'achalot Asurot 9:6 | **המעושן והמבושל בחמי טבריא — אין לוקין עליו** | Negative cases. Note: "ein lokin" has two possible readings (not derech bishul at all, or derech bishul without malkot) |
| Maggid Mishneh on Rambam 9:6 | Meusshan = be'aya in Yerushalmi, chamei tverya = shave le-meusshan | Explains Rambam via Yerushalmi source |

### Acharonim / Codifiers
| Reference | Content | Role |
|-----------|---------|------|
| Tur YD 87:1 | **שאינו אסור מן התורה אלא דרך בישול אבל מדרבנן אסור בכל ענין** | Codification of principle + blanket de-rabanan |
| Beit Yosef YD 87:2 | **כ"כ הרשב"א בת"ה** | Attributes Tur's formulation to Rashba |
| Beit Yosef YD 87:6 | Detailed analysis of Rambam's cases | Connects Rambam to Yerushalmi be'aya |
| Shulchan Aruch YD 87:1 | Codifies lashon of Tur | Operative halacha |

## Two Source Levels
- **Gemara**: establishes that BB is talui be-bishul, limits limud scope (Rava)
- **Rishonim**: extends to achila — de-oraita achila also requires derech bishul (Rashba → Tur → SA)

## Machloket Map

### Rashba vs Tur (mechanism of de-rabanan)
| Aspect | Rashba | Tur |
|--------|--------|-----|
| De-rabanan mechanism | Specific gezera: שמא יעלה באלפס ראשון | Flat: מדרבנן אסור בכל ענין |
| Ta'am | Each case has its own reason; where inapplicable → no issur | No ta'am — absolute |
| Kli sheni boundary | Explicit: כלי שני אינו מבשל → not derech bishul | Not mentioned |
| Consequence | Where ta'am doesn't apply → mutar | Always de-rabanan, no exceptions |

### Epistemic Zones (from all sources)
| Method | Status | Source |
|--------|--------|--------|
| bishul_al_ha_esh | ודאי כן (all agree) | Consensus |
| tzonein | ודאי לא (all agree) | Rashba explicit, consensus |
| meusshan | בעיא דלא איפשיטא | Yerushalmi Nedarim 6:1 |
| chamei_tverya | שוה למעושן | Maggid Mishneh |
| metugan | בעיא | Yerushalmi Nedarim 6:1 |
| toldot_ha_esh | No consensus — per-posek | Modern poskim |
| kli_sheni | Rashba: vadai_lo. Others: not classified. | Rashba-specific |

## Key Architectural Decisions

1. **Two functions, not one concept**: Definer (Rashba) + Limiter (Rava)
2. **M not E**: cooking_method is property of mixture, not separate event
3. **Additive Kripke**: worlds inherit from base, override/endorse as needed
4. **Positive de-rabanan**: Tur's bekhol inyan is independent assertion, NOT derived from NOT
5. **Rashba restricts_scope**: must override mechaber's flat rule, not add alongside
6. **Atomic package**: modify mechaber.hll + add new predicates + encoding_gap — all in one step
7. **Encoding_gap**: unclassified method ≠ heter, ≠ issur — "model incomplete"

## Complexity
Score: 8/10
- Multi-source-level derivation (gemara → rishonim)
- Rashba/Tur separation required (different mechanisms)
- 3 epistemic zones + per-world classification
- 4 unresolved be'ayot from Yerushalmi
- First use of @interprets in codebase
- Modifies existing mechaber.hll rules

## Dependencies
- YD 87:1 (existing beheima rules — will be modified)
- engine/priorities.hll (de-oraita subsumes de-rabanan)
- engine/safek.hll (sfeka de-oraita le-chumra for textual safek)
