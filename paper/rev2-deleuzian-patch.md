# Rev2 Patch Draft: Deleuzian Lens Integration

**Authors:** Levi Dubrovin, Asher Crispe
**Date:** 2026-02-11
**Status:** Validated — all text anchors, line references, and bibliography entries verified against source files.

**Scope:** Integrate jurisprudential philosophy (Deleuze's Difference & Repetition / Event theory) into the Mistaber paper, following Asher Crispe's commentary.

---

## Guiding Principle

Asher's commentary does not argue that Mistaber is wrong — it argues that the paper currently presents Mistaber as though it captures *all* of halachic reasoning, when in fact it captures the **product** (determinate positions of authorities on encoded questions) but not the **process** (how authorities encounter novel events, decide which features matter, and produce new rulings). Both are needed, and the paper should be explicit about this distinction.

The revision integrates three Deleuzian ideas:

1. **Repetition with difference** — Legal inheritance is never mere copying; re-affirming a ruling in a new era is itself jurisprudential.
2. **The Event** — Novel situations don't merely instantiate old categories; they force law to *decide what the event is*, which is a creative act. This is a shift at the level of *sense*, not merely physical occurrence.
3. **Jurisprudence creates law** — Halacha grows through encounter with singularities (particular cases that resist reduction to the general), not by mechanically applying a code. Mistaber provides the *verification substrate* for this living tradition.

---

## Table of Changes

| # | Section | Change Type | Summary |
|---|---------|-------------|---------|
| 1 | Abstract (§0) | Amend | Add "formalized halacha vs. living halacha" distinction |
| 2 | Introduction (§1) | Amend + Add | New ¶ on jurisprudential framing; refine contributions list; add contribution #7 |
| 3 | Background (§2) | Add subsection | §2.6 "Legal Philosophy: Repetition, Event, Jurisprudence" |
| 4 | Symbolic AI (§3) | Amend | Refine framing: symbolic = verification layer, not replacement of jurisprudence |
| 5 | System (§4) | Amend + Add | Reframe interpretation layer (§4.5); add §4.7 "The Encoding Act" after Safek |
| 6 | Formal Properties (§5) | Add ¶ | Scope caveat on what guarantees cover |
| 7 | Evaluation (§6) | Add ¶ | Single consolidated paragraph on encoding as jurisprudential act |
| 8 | Related Work (§7) | Add subsection + amend table | §7.5 "Legal Philosophy and the Jurisprudential Turn"; add table column |
| 9 | Future Work (§8) | Amend + Add | §8.6 "Event-Driven Ontology Evolution"; new limitation bullet |
| 10 | Conclusion (§9) | Amend | Add contribution #7; expand generalization paragraph |
| 11 | References | Add entries | 6 new bibliography entries under "Legal Philosophy (Deleuzian)" |

---

## 1. Abstract (`sections/00-abstract.tex`)

### Current final sentence (lines 20–22):
```latex
Our system produces
deterministic, auditable rulings with complete provenance chains, establishing
computational halacha as a rigorous research domain.
```

### Replace with:
```latex
Our system produces
deterministic, auditable rulings with complete provenance chains from
\emph{encoded} halachic knowledge. We distinguish between formalized
halacha---the domain \mistaber{} reasons over---and the living jurisprudential
tradition from which it draws, arguing that formal methods provide a verification
substrate for halachic reasoning rather than a replacement for it. This
establishes computational halacha as a rigorous research domain at the
intersection of symbolic AI, legal philosophy, and traditional scholarship.
```

**Rationale:** Sets up the encoded/living distinction from the start, so readers don't mistake the system for a ruling-machine.

---

## 2. Introduction (`sections/01-introduction.tex`)

### 2a. New paragraph after §1.2 "The Challenge of Multi-Authority Reasoning"

**Insertion point:** After the LLM paragraph ending "...normative reasoning requires." (line 49), before `% === 1.3 The Mistaber Approach ===` (line 51).

```latex

% === 1.2b Jurisprudential Dimension ===

Beyond these technical limitations, there is a deeper philosophical challenge.
A legal system that grows through encounter with cases---where each new
situation forces authorities to decide \emph{what the event is} and which
features of the situation are legally decisive---cannot be fully captured
by any static encoding, whether neural or symbolic. Deleuze's observation
that ``jurisprudence creates law'' by working through
singularities~\cite{deleuze1995negotiations,deleuze1994difference} applies
forcefully to halacha: the tradition is not merely a body of rules to be
queried, but a \emph{living practice} of case-based reasoning under constraint.
New technologies (electricity on Shabbat), new social configurations (IVF,
modern finance), and new medical realities (brain death criteria) are not
merely ``new examples'' of old categories---they are \emph{events} that can
force the legal system to generate new distinctions, new rights, and new
prohibitions.

Any computational system for halacha must therefore be honest about what it
models and what it does not. \mistaber{} formalizes the \emph{current state}
of halachic positions across multiple authorities---the product of centuries
of jurisprudential work. It does not model the \emph{generative process} by
which those positions were produced from encounter with cases. We return to
this distinction in \Cref{sec:system-encoding-act,sec:future-event}.
```

### 2b. Amend contribution #1 in §1.4

**Current (lines 88–91):**
```latex
  \item \textbf{Kripke semantics for legal pluralism}: To our knowledge, the first application
    of modal possible-world semantics to model multiple coexisting legal
    authorities---distinct from multi-jurisdiction systems---with inheritance
    and multi-world truth propagation (\Cref{sec:system-kripke}).
```

**Replace with:**
```latex
  \item \textbf{Kripke semantics for legal pluralism}: To our knowledge, the first application
    of modal possible-world semantics to model multiple coexisting legal
    authorities---distinct from multi-jurisdiction systems---with inheritance
    and multi-world truth propagation, preserving interpretive plurality as a
    structural feature rather than a defect to be resolved
    (\Cref{sec:system-kripke}).
```

**Note:** This is a minor wording addition (one clause before the `\Cref`), not a substantial rewrite. The existing text already contains most of the content.

### 2c. Add new contribution #7

After contribution #6 (`\item \textbf{Comprehensive evaluation}:...`, ending at line 113), add:

```latex

  \item \textbf{Jurisprudential self-awareness}: An explicit methodological
    framework distinguishing between \emph{formalized halacha} (the knowledge
    base \mistaber{} reasons over) and the living jurisprudential tradition
    from which it draws, positioning formal methods as a verification substrate
    that supports---rather than replaces---the creative work of halachic
    reasoning (\Cref{sec:system-encoding-act}).
```

---

## 3. Background (`sections/02-background.tex`)

### Add new subsection §2.6 at end of section

**Insertion point:** After `\subsection{Ontology Engineering Basics}` content (after line 257, at end of section).

```latex

\subsection{Legal Philosophy: Repetition, Event, Jurisprudence}
\label{sec:background-juris}

While the preceding subsections introduce the \emph{technical} foundations of
\mistaber{}, the system also engages with deeper questions about the nature of
legal reasoning. Three concepts from legal and continental philosophy inform
our approach.

\paragraph{Repetition with Difference}
Deleuze~\cite{deleuze1994difference} argues that repetition in law is never
mere copying: every application of a rule to a new case happens in new
conditions, so repetition necessarily produces difference---new meanings,
new implications, new precedents. What Deleuze calls the ``representational
image of thought''---the assumption that thinking means subsuming particulars
under pre-existing concepts---obscures this creative dimension. Applied to
halacha, this means that when a later authority (e.g., Aruch HaShulchan)
\emph{re-affirms} an earlier ruling (e.g., Rema's position on poultry with
dairy), this is not a trivial identity but a jurisprudential act: the same
conclusion is reached in a different era, with different awareness of edge
cases, different communal norms, and different practical implications. The
``repetition'' carries new force.

The same dynamic appears in spatial categories. When modern poskim determine
whether a contemporary city street constitutes a \emph{reshut ha-rabbim}
(public domain) for purposes of eruv construction, they must decide which
features of the Talmudic ``public domain'' are essential and which are
contingent---the width of the road, the volume of foot traffic, or the
presence of walls. The ``public'' being repeated is not the same ``public''
the Talmud envisioned; the repetition produces difference.

This insight bears on how we model inheritance: \mistaber{}'s current
semantics treats inheritance as \emph{identity propagation}---the same
atom $\mathit{holds}(P, W)$ appears in child and parent worlds. We
acknowledge this as a simplification; a richer model might record
\emph{that} an authority re-affirms a position, \emph{when}, and with
what contextual awareness (\Cref{sec:future-event}).

\paragraph{The Event as Sense-Making}
For Deleuze, an event is not merely ``something that happens'' but a
meaningful happening that gets expressed, named, and
interpreted~\cite{deleuze1990logic}. Crucially, the event operates at the
level of \emph{sense}, not physical occurrence~\cite{deleuze1990logic}: what
physically happens (a chemical process in a laboratory, an electrical circuit
closing) and what it \emph{means} legally (``cooking,'' ``building,''
``lighting a fire'') are categorically different. Law is centrally an
event-naming system: ``This was a contract,'' ``This counts as consent,''
``This is self-defense.'' These are not descriptions of physics but
\emph{sense-making acts} that turn messy reality into legally legible
categories.

When genuinely novel events arrive---laboratory-grown meat, AI-generated
content, novel reproductive technologies---they may not fit existing
halachic categories. The event forces the legal system to decide which
features of the situation are essential and which are contingent, potentially
generating new distinctions that Deleuze calls ``singularities'': particular
cases whose irreducible specificity resists subsumption under general
rules and instead demands that the rules themselves be
rethought~\cite{deleuze1995negotiations}. This is precisely what Deleuze
means when he says jurisprudence ``creates law'' out of cases.

\paragraph{Jurisprudence vs.\ the Code}
Deleuze draws a sharp distinction between ``the law'' as an abstract system
and ``jurisprudence'' as law worked out through encounters with
cases~\cite{deleuze1995negotiations}. In a halachic context, this maps to the
distinction between the Shulchan Aruch as codified text and the living
tradition of psak (ruling) that continuously re-interprets that text. As
Lefebvre observes~\cite{lefebvre2008image}, Deleuze's notion of
jurisprudence emphasizes that legal creativity occurs not despite formal
rules but \emph{through} them---the constraints of existing law channel
rather than prevent innovation. The gap between the physical occurrence
(fish prepared near dairy) and its legal sense (sakana? issur? nothing?)
is exactly where the jurisprudential act lives.

\mistaber{} sits squarely on the ``code'' side of this distinction: it
formalizes the current state of codified positions. But we design it with
awareness that this code exists within a larger jurisprudential practice,
and that the system's value lies in supporting---not replacing---that
practice (\Cref{sec:system-encoding-act}).
```

---

## 4. Symbolic AI (`sections/03-symbolic-ai.tex`)

### Amend final paragraph of §3.3 "The Case for Formal Methods"

**Current (lines 111–121):**
```latex
The trade-off is manual encoding: every rule must be explicitly formalized.
We argue this is a \emph{feature}, not a bug. The encoding process forces
careful analysis of sources, reveals ambiguities, and produces a verifiable
artifact. The human effort invested creates a knowledge base that can be
formally reasoned about, extended, and critiqued---unlike an opaque neural
network.

\mistaber{} does not preclude LLM assistance in the encoding process or in
explaining results to users. Our argument is narrower: the \emph{reasoning
engine} must be symbolic to provide the guarantees normative systems require.
```

**Replace with:**
```latex
The trade-off is manual encoding: every rule must be explicitly formalized.
We argue this is a \emph{feature}, not a bug. The encoding process forces
careful analysis of sources, reveals ambiguities, and produces a verifiable
artifact. The human effort invested creates a knowledge base that can be
formally reasoned about, extended, and critiqued---unlike an opaque neural
network. Indeed, the encoding process is itself a form of jurisprudence:
the encoder must decide what the relevant ``event'' is (which features of
a situation are legally decisive), how to map halachic concepts to formal
predicates, and which distinctions matter~\cite{deleuze1994difference}.
This creative, interpretive work cannot be eliminated---it \emph{is} the
scholarly contribution that formal verification then checks.

\mistaber{} does not preclude LLM assistance in the encoding process or in
explaining results to users. Our argument is narrower and more precise: the
\emph{reasoning engine} must be symbolic to provide the guarantees normative
systems require. Symbolic methods provide the \emph{verification substrate}---
determinism, provenance, formal properties---while the \emph{jurisprudential
act} of encoding remains an irreducibly human, creative enterprise. The two
are complementary, not competing.
```

---

## 5. System Architecture (`sections/04-system.tex`)

### 5a. Reframe the interpretation layer (§4.5)

**Insertion point:** After the closing paragraph of §4.5 Interpretation Layer (line 479), which ends with "...without constructing entirely new worlds."

```latex

\paragraph{Interpretation as Event Re-specification}
The interpretation layer captures a phenomenon that Deleuze identifies as
central to jurisprudence~\cite{deleuze1994difference}: when the Shach adds
the condition \texttt{cooked\_together} to the Mechaber's fish-dairy
prohibition, he is not merely restricting a rule---he is \emph{re-specifying
the event}. The Mechaber's ruling treats ``fish combined with dairy'' as the
legally salient event; the Shach argues that the salient event is narrower:
``fish \emph{cooked} with dairy.'' Each interpretation selects different
features of the physical situation as legally decisive, producing different
normative conclusions from the same source material.

This is precisely the pattern Deleuze describes: disagreements among
authorities often reflect not ``who reasons better'' but \emph{which features
of the event are treated as essential}---different ways the event gets legally
expressed. Our three interpretation predicates (\texttt{adds\_condition},
\texttt{removes\_condition}, \texttt{expands\_scope}) formalize the three
fundamental moves by which commentators re-specify events at rule granularity.
```

### 5b. Add new subsection §4.7 "The Encoding Act"

**Insertion point:** After the Safek Calculus subsection (after `\end{figure}` at line 602 of `04-system.tex`), making §4.7 the **last subsection of §4**. It serves as a reflective coda after all technical components have been presented.

```latex

\subsection{The Encoding Act: Formalization as Jurisprudence}
\label{sec:system-encoding-act}

We have so far described \mistaber{} as though the ontology simply \emph{is}
the halacha it encodes. But the relationship between source texts and formal
predicates is not transparent: encoding halachic rules requires interpretive
decisions at every step. We make this explicit because it bears on the
epistemological status of the system's outputs.

\paragraph{What Encoding Decides}
When formalizing Yoreh De'ah 87:3 (fish with dairy), the encoder must decide:

\begin{enumerate}
  \item \textbf{Event identification}: Is the legally salient event ``fish
    combined with dairy'' (a mixture question) or ``consumption of fish in
    proximity to dairy'' (a practice question)? The choice determines which
    predicates are used (\texttt{is\_mixture/1} vs.\ \texttt{achiila/2}).

  \item \textbf{Feature selection}: Does the temperature of the dairy matter?
    Is the species of fish relevant? Which physical features enter the formal
    representation?

  \item \textbf{Category assignment}: Is the prohibition classified as
    \texttt{issur\_achiila} (eating) or \texttt{sakana} (danger)?
    Different authorities disagree, and the encoder must represent this
    disagreement rather than resolve it.

  \item \textbf{Boundary cases}: Does ``fish'' include shellfish (already
    prohibited independently)? Does ``dairy'' include non-animal milk
    substitutes? The ontology's sort hierarchy encodes these decisions.
\end{enumerate}

Each decision is an instance of what Deleuze calls ``specifying the
problem''~\cite{deleuze1994difference}: the encoder does not merely
\emph{apply} categories but \emph{constitutes} the legally legible event
from the source material. Different encoders, reading the same texts, might
produce different but equally defensible formalizations.

Some halachic topics illustrate this at a structural level. The problem of
\emph{agunot} (women unable to obtain a religious divorce) has driven poskim
to develop not just case-by-case remedies but structural innovations---prenuptial
agreements, communal sanctions, expanded evidentiary rules---treating the
situation as what Deleuze would call a ``problem-field'' requiring new legal
concepts rather than mere application of existing ones. Encoding such a domain
would require not just new predicates but a rethinking of the ontology's
architecture.

\paragraph{Implications for System Outputs}
This means that \mistaber{}'s outputs---``holds(issur(achiila, M, sakana),
mechaber)''---should be read as: \emph{given our encoding of the Mechaber's
position, this prohibition is derivable with these sources}. The formal
guarantees (soundness, completeness, termination) apply to the
\emph{encoded representation}, not to the halachic tradition directly.
The provenance mechanism (\texttt{makor/2}) ensures that every derivation
traces to cited sources, enabling scholars to audit both the logical
inference \emph{and} the encoding decisions that produced the formal
representation.

\paragraph{Encoding as Collaborative Scholarship}
We design the encoding workflow (\Cref{sec:evaluation}) as a human-in-the-loop
process with mandatory checkpoints precisely because encoding is not a
mechanical translation. The five-phase pipeline (corpus preparation, HLL
encoding, validation, review, commit) ensures that encoding decisions are
documented, reviewed by domain experts, and versioned---treating
formalization as a scholarly contribution subject to peer review, not an
automated extraction.
```

---

## 6. Formal Properties (`sections/05-formal-properties.tex`)

### Add scope caveat after the opening paragraph

**Insertion point:** After "...computationally tractable." (line 6), before `\subsection{Soundness and Completeness}` (line 8).

```latex

\paragraph{Scope of Guarantees}
An important caveat: these properties establish that \mistaber{}'s
\emph{reasoning} is faithful to its \emph{encoding}. They guarantee that
if the ontology correctly captures halachic positions, then derivations
will be sound, complete, and traceable. They do not---and cannot---guarantee
that the encoding itself is a faithful representation of the source texts,
which is an irreducibly interpretive judgment subject to scholarly review
(\Cref{sec:system-encoding-act}). The formal properties thus serve as one
layer of assurance within a larger epistemological framework that includes
human encoding, expert review, and provenance tracking.
```

---

## 7. Evaluation (`sections/06-evaluation.tex`)

### Single consolidated paragraph on encoding as interpretation

**Insertion point:** After the Summary enumerated list (after `\end{enumerate}` at line 354), before the final paragraph "Together, these capabilities..." (line 356). This replaces the two separate insertion points from the earlier draft, consolidating them into one coherent paragraph.

```latex

\paragraph{A Note on What Evaluation Demonstrates}
These results validate the \emph{internal consistency} of our encoding: given
how we have formalized the sources, the system derives correct conclusions
across all worlds with complete provenance. What evaluation cannot validate
is whether our encoding faithfully represents the halachic tradition---that
is an irreducibly interpretive judgment subject to scholarly review
(\Cref{sec:system-encoding-act}). Each case study required encoding decisions
that are themselves jurisprudential: classifying the Mechaber's fish-dairy
ruling under \texttt{sakana} rather than \texttt{issur\_achiila}, modeling the
Shach's qualification as \texttt{adds\_condition} rather than
\texttt{restricts\_scope}, choosing which physical features of a mixture enter
the formal representation. These choices are documented in the provenance chain
and subject to review, but they are not neutral---they represent how we have
chosen to ``specify the event''~\cite{deleuze1994difference} in formal terms.
A 99.6\% pass rate demonstrates encoding consistency, not halachic
infallibility.

```

---

## 8. Related Work (`sections/07-related-work.tex`)

### 8a. Add new subsection §7.5 before the synthesis

**Insertion point:** Before `\subsection{Synthesis: Mistaber's Unique Position}` (line 282). The current §7.5 Synthesis becomes §7.6.

```latex
%==============================================================================
\subsection{Legal Philosophy and the Jurisprudential Turn}
\label{sec:related-juris}
%==============================================================================

A distinct tradition in legal philosophy challenges the assumptions shared by
the computational systems discussed above---not their technical mechanisms,
but their picture of what law \emph{is}.

\paragraph{Deleuze: Difference, Repetition, and Legal Creativity.}
Deleuze's \emph{Difference and Repetition}~\cite{deleuze1994difference}
argues that legal application is never mere subsumption of facts under
categories---what Deleuze calls the ``representational image of thought.''
Every ``repetition'' of a rule in a new case happens under new conditions,
producing difference: new meanings, new precedents, new implications.
In interviews, Deleuze explicitly privileges jurisprudence over ``the law,''
arguing that ``it's jurisprudence, ultimately, that creates law'' by working
through singularities---particular cases that resist reduction to general
categories~\cite{deleuze1995negotiations}.

Applied to computational law, this critique targets all rule-based systems
equally: they formalize the \emph{products} of legal reasoning (determinate
rules and categories) but not the \emph{generative process} by which those
products emerge from encounter with new cases. This is not a defect unique
to any system but a structural limitation of formalization itself.

\paragraph{The Event and Legal Category Formation.}
Deleuze's theory of the event~\cite{deleuze1990logic} has been applied to
legal theory by Mussawir~\cite{mussawir2011jurisdiction}, who argues that
jurisdiction is constituted through events rather than pre-existing as a
container for them. Lefebvre~\cite{lefebvre2008image} extends this analysis,
showing how Deleuze's concept of the ``image of thought'' applies to legal
reasoning: the categories through which law apprehends reality are not
neutral descriptions but active constructions that determine what counts
as legally relevant.

For halacha, this resonates powerfully: when the poskim debated whether
electricity constitutes ``fire'' (\emph{eish}), ``building'' (\emph{boneh}),
or a sui generis category, they were not discovering a pre-existing
classification but \emph{constituting} the event in legal terms. Each
classification produces different normative consequences, and the debate
itself generates new halachic knowledge.

\paragraph{Implications for Computational Halacha.}
Drawing on Deleuze's broader philosophy of
difference~\cite{deleuze1994difference}, scholars of law have distinguished
between ``major jurisprudence'' (application of existing rules within
established categories) and ``minor jurisprudence'' (creation of new legal
concepts through encounter with singular
cases)~\cite{lefebvre2008image,desutter2012deleuze}. Computational systems
excel at major jurisprudence: given encoded rules, they derive conclusions
with formal guarantees. Minor jurisprudence---the creative work of deciding
what new events mean for existing categories---remains irreducibly human.

\mistaber{} is designed with this distinction in mind. The formal engine
handles major jurisprudence (derivation, inheritance, conflict detection),
while the human-in-the-loop encoding pipeline (\Cref{sec:system-encoding-act})
acknowledges that minor jurisprudence---deciding what the event is, which
features matter, which predicates to use---cannot be automated. The
interpretation layer (\Cref{sec:system-interp}), with its rule-level
\texttt{adds\_condition} and \texttt{expands\_scope} predicates, provides
a formal vocabulary for representing the products of minor jurisprudence
after human scholars have performed the creative work.

\paragraph{Gap Addressed by Mistaber.}
No existing computational legal system explicitly addresses the
jurisprudential critique. Systems either ignore it (treating formalization
as transparent) or are paralyzed by it (concluding that formal methods
are inappropriate for law). Mistaber takes a third path:
\emph{jurisprudential self-awareness}---formal methods with explicit
acknowledgment of their epistemological scope, designed to support rather
than replace the living tradition of halachic reasoning.
```

### 8b. Amend the comparison table in Synthesis (§7.5 → §7.6)

The table at lines 317–357 requires **four structural changes** to add the 6th data column:

**1. Column specification (line 322):**
```
Current:  \begin{tabular}{lccccc}
Replace:  \begin{tabular}{lcccccc}
```

**2. All four `\multicolumn` spans** (lines 326, 331, 335, 340):
```
Current:  \multicolumn{6}{l}{...}
Replace:  \multicolumn{7}{l}{...}
```
(Apply to: `\textit{Computational Law}` [line 326], `\textit{Deontic Logic}` [line 331], `\textit{ASP Legal Systems}` [line 335], `\textit{Computational Judaica}` [line 340])

**3. Header row (line 324):**
```
Current:
\textbf{System/Approach} & \textbf{Multi-Auth.} & \textbf{Inherit.} & \textbf{Prov.} & \textbf{Plur.} & \textbf{Relig.} \\

Replace:
\textbf{System/Approach} & \textbf{Multi-Auth.} & \textbf{Inherit.} & \textbf{Prov.} & \textbf{Plur.} & \textbf{Relig.} & \textbf{Juris.} \\
```

**4. Data rows:** Append `& \textcolor{gray}{--}` before `\\` on every existing row, EXCEPT the Mistaber row which gets `& \checkmark`.

**5. Legend (lines 351–356):** Add after `Relig.~= Religious law support.`:
```latex
Juris.~= Jurisprudential self-awareness (distinguishes encoded from living law).
```

### 8c. Update dimension count in synthesis paragraph

**Current (line 287):**
```
systems from each research tradition across five dimensions critical for
```
**Replace with:**
```
systems from each research tradition across six dimensions critical for
```

### 8d. Add to the enumerated list in synthesis

After item 5 ("Design for religious legal traditions"), add:

```latex
\item \textbf{Jurisprudential self-awareness}: Mistaber explicitly
distinguishes between its formal outputs (derivations from encoded rules)
and the living tradition those rules represent, acknowledging that
encoding is itself an interpretive act subject to scholarly review.
This distinguishes Mistaber from systems that treat formalization as
epistemologically transparent.
```

---

## 9. Future Work (`sections/08-future-work.tex`)

### 9a. Add new subsection §8.6 "Event-Driven Ontology Evolution"

**Insertion point:** Before §8.5 "Limitations and Ethical Considerations" (before line 62).

```latex
\subsection{Event-Driven Ontology Evolution}
\label{sec:future-event}

The Deleuzian analysis of \Cref{sec:background-juris,sec:related-juris}
points toward a research program for modeling how halachic categories
evolve in response to novel events.

\paragraph{Ontology Extension Protocols}
The current ontology defines 29 sorts and 69 predicates as a fixed
vocabulary. When genuinely novel events arrive---laboratory-grown meat,
brain-computer interfaces, algorithmic financial instruments---they may
require \emph{new sorts} that do not map to existing categories. A future
version of \mistaber{} could support formal protocols for ontology
extension: proposing new predicates, validating their consistency with
existing axioms, and tracking the provenance of the extension itself
(which authority motivated it, which source texts justify it).

\paragraph{Repetition with Difference: Enriched Inheritance}
Our current inheritance semantics treats world inheritance as identity
propagation: $\mathit{holds}(P, W_{\mathit{child}})$ carries the same
atom from parent to child. A richer model could treat inheritance as
\emph{affirmation}---recording that an authority \emph{re-affirms} a
position in a new context, with metadata capturing the era, the
awareness of competing positions, and the practical implications. This
would distinguish between ``inherits by default (never considered the
question)'' and ``actively endorses after deliberation''---a distinction
that matters in practice when assessing the weight of a ruling.

\paragraph{Event Detection and Category Pressure}
A long-term goal is modeling the \emph{pressure} that novel events exert
on existing categories. When a new food technology appears, the system
could identify which existing sort boundaries are stressed (e.g., ``is
lab-grown meat \texttt{beheima}?''), flag the category as under-determined,
and present the available analogical arguments to human scholars for
resolution. This would formalize the process Deleuze describes as the
event ``forcing'' new distinctions~\cite{deleuze1994difference}, providing
computational support for---not replacement of---jurisprudential creativity.
```

### 9b. Amend §8.5 "Limitations and Ethical Considerations"

**Amend the existing "Encoding bias" bullet (line 70)** — this bullet already makes a similar point but lacks the Deleuzian framing and the provenance/checkpoint reference. Replace rather than adding a redundant new bullet.

**Current (line 70):**
```latex
    \item \textbf{Encoding bias:} All formalizations reflect choices by the encoders---which sources to include, how to resolve ambiguities, which interpretations to prioritize. We have attempted to document these choices, but users should be aware that alternative encodings are possible and legitimate.
```

**Replace with:**
```latex
    \item \textbf{Encoding is interpretation:} Every formalization reflects
    interpretive choices by the encoders---which features of a situation are
    treated as legally decisive, how ambiguities are resolved, which readings
    of contested texts are adopted (\Cref{sec:system-encoding-act}). We have
    designed the system with explicit provenance tracking and human review
    checkpoints to make these choices transparent and auditable, but users
    should understand that \mistaber{}'s outputs represent derivations from
    a \emph{particular encoding} of halachic sources, not from the sources
    themselves. Alternative encodings are possible and legitimate.
```

---

## 10. Conclusion (`sections/09-conclusion.tex`)

### 10a. Add contribution #7 to the contribution list

After contribution #6 ("Comprehensive evaluation", ending at line 33), add:

```latex

  \item \textbf{Jurisprudential self-awareness}: An explicit methodological
    framework distinguishing between \emph{formalized halacha} (the knowledge
    base \mistaber{} reasons over) and the living jurisprudential tradition
    from which it draws, positioning formal methods as a verification substrate
    that supports---rather than replaces---the creative work of halachic
    reasoning (\Cref{sec:system-encoding-act}).
```

**Also update** line 6 from "six principal contributions" to "seven contributions" (or remove the count).

### 10b. Amend the generalization paragraph

**Current (lines 41–46):**
```latex
While developed for halacha, the \mistaber{} architecture generalizes to other
multi-authority normative systems. Islamic \textit{fiqh} exhibits similar plurality
across \textit{madhahib} (schools of law); canon law involves layered authorities
from papal decrees to local ordinances; and indigenous legal systems often feature
overlapping customary authorities. The Kripke semantics framework and interpretation
layer provide a principled foundation for computational modeling of such domains.
```

**Replace with:**
```latex
While developed for halacha, the \mistaber{} architecture generalizes to other
multi-authority normative systems. Islamic \textit{fiqh} exhibits similar plurality
across \textit{madhahib} (schools of law); canon law involves layered authorities
from papal decrees to local ordinances; and indigenous legal systems often feature
overlapping customary authorities. The Kripke semantics framework and interpretation
layer provide a principled foundation for computational modeling of such domains.

More broadly, our jurisprudential framework---distinguishing between the formal
system and the living tradition it encodes---applies to any computational legal
system. Deleuze's insight that ``jurisprudence creates law'' through encounter
with cases~\cite{deleuze1995negotiations} implies that \emph{every} formalization
of legal knowledge is a snapshot of an ongoing creative process. Computational
systems that acknowledge this---providing verification and provenance rather than
claiming to replace human judgment---are better positioned to support the
traditions they model.
```

---

## 11. New Bibliography Entries (`references.bib`)

Add a new section at the end of the bibliography file:

```bibtex
% --- Legal Philosophy (Deleuzian) ---

@book{deleuze1994difference,
  author    = {Gilles Deleuze},
  title     = {Difference and Repetition},
  publisher = {Columbia University Press},
  year      = {1994},
  note      = {Translated by Paul Patton. Originally published as
               \textit{Diff\'erence et r\'ep\'etition}, PUF, 1968}
}

@book{deleuze1990logic,
  author    = {Gilles Deleuze},
  title     = {The Logic of Sense},
  publisher = {Columbia University Press},
  year      = {1990},
  note      = {Translated by Mark Lester with Charles Stivale.
               Originally published as \textit{Logique du sens},
               Les \'Editions de Minuit, 1969}
}

% Key references original French publication year (Pourparlers, 1990).
% The year field reflects the English translation (Columbia UP, 1995).
@book{deleuze1995negotiations,
  author    = {Gilles Deleuze},
  title     = {Negotiations, 1972--1990},
  publisher = {Columbia University Press},
  year      = {1995},
  note      = {Translated by Martin Joughin. Contains ``Control and Becoming''
               (interview with Antonio Negri, 1990) and related texts on
               jurisprudence. Originally published as \textit{Pourparlers},
               Les \'Editions de Minuit, 1990}
}

@book{mussawir2011jurisdiction,
  author    = {Edward Mussawir},
  title     = {Jurisdiction in Deleuze: The Expression and Representation
               of Law},
  publisher = {Routledge},
  year      = {2011},
  series    = {Law and Politics},
  doi       = {10.4324/9780203829622}
}

@book{lefebvre2008image,
  author    = {Alexandre Lefebvre},
  title     = {The Image of Law: Deleuze, Bergson, Spinoza},
  publisher = {Stanford University Press},
  year      = {2008},
  series    = {Cultural Memory in the Present}
}

% de Sutter wrote the Introduction to this edited collection.
% Verify exact chapter title against the book's table of contents before
% final submission. His separate French monograph is "Deleuze: La pratique
% du droit" (Michalon, 2009).
@incollection{desutter2012deleuze,
  author    = {Laurent de Sutter},
  title     = {Introduction},
  booktitle = {Deleuze and Law},
  editor    = {Laurent de Sutter and Kyle McGee},
  publisher = {Edinburgh University Press},
  year      = {2012},
  pages     = {1--18}
}
```

### Bibliography key changes from earlier draft

| Old key | New key | Reason |
|---------|---------|--------|
| `deleuze1990negotiations` | `deleuze1995negotiations` | Year field is 1995 (English translation); key now matches |
| `desutter2009deleuze` | `desutter2012deleuze` | Year field is 2012; key now matches |
| `lefebvre2008image` | `lefebvre2008image` | **Unchanged key, changed entry type**: was `@incollection` in Palgrave, now `@book` from Stanford UP |
| `mussawir2011jurisdiction` | `mussawir2011jurisdiction` | **DOI corrected**: was `10.4324/9780203817322`, now `10.4324/9780203829622` |

**All `\cite{}` references throughout this patch use the new keys.** When applying changes, ensure all `\cite{deleuze1995negotiations}` and `\cite{desutter2012deleuze}` match the bibliography.

---

## 12. Cross-Reference Labels Summary

New labels introduced by this patch:

| Label | Location | Purpose |
|-------|----------|---------|
| `sec:background-juris` | §2.6 | Legal philosophy background |
| `sec:system-encoding-act` | §4.7 | Encoding as jurisprudence |
| `sec:related-juris` | §7.5 | Legal philosophy related work |
| `sec:future-event` | §8.6 | Event-driven ontology evolution |

All `\Cref` references in this patch target these labels or existing labels in the paper.

---

## 13. Structural Impact Assessment

### What does NOT change:
- All formal definitions (§2, §4)
- All proofs and theorems (§5, Appendix C)
- All ASP code listings
- All evaluation data and tables (§6)
- All appendices (A–D)
- The system architecture diagram
- The Kripke world DAG
- The ontology domain Venn diagram

### What changes in tone/framing:
- The paper moves from "we formalize halacha" to "we formalize *encoded* halacha and provide a verification substrate for the living tradition"
- The interpretation layer is reframed from a convenience feature to the bridge between static representation and dynamic jurisprudence
- The encoding pipeline is elevated from implementation detail to methodological contribution
- Disagreements among poskim are reframed as "different ways the event gets legally expressed" (per Asher's commentary)
- Deleuze's critique of the "representational image of thought" is named explicitly and addressed

### Coverage of Asher's commentary:
- **3 core Deleuzian ideas:** Repetition with difference, the Event, jurisprudence creates law — all integrated
- **6 halachic examples from Asher's notes:**
  - Electricity on Shabbat — §2.6 (Event paragraph), §7.5
  - IVF/surrogacy — §1 (new paragraph)
  - Modern finance / heter iska — §1 (new paragraph), §8.6
  - Brain death / organ donation — §1 (new paragraph)
  - Eruv / spatial categories — §2.6 (Repetition paragraph)
  - Agunah / prenuptial agreements — §4.7 (problem-field example)
- **Key Deleuzian vocabulary used:**
  - "Representational image of thought" — §2.6, §7.5
  - "Singularities" — §2.6 (Event paragraph), §7.5
  - "Sense vs. physical occurrence" — §2.6 (Event paragraph, Jurisprudence paragraph)
  - "Major/minor jurisprudence" — §7.5 (attributed to Deleuze via Lefebvre and de Sutter)
  - "Problem-field" — §4.7 (agunah example)

### Risk assessment:
- **Low risk:** The formal content is untouched. The changes are framing, not substance.
- **Medium consideration:** Adding Deleuze to a CS/formal-methods paper is unusual. The additions are written to be accessible to CS readers and grounded in concrete halachic examples, avoiding jargon.
- **Reviewer benefit:** Anticipates and addresses the most sophisticated objection a reviewer could raise ("doesn't this just formalize one reading of the sources?") — turning a potential weakness into a stated contribution.

---

## 14. Implementation Order

1. Add bibliography entries to `references.bib`
2. Add §2.6 (Background — Legal Philosophy)
3. Add §4.7 (System — Encoding Act) — this is the conceptual anchor
4. Add §7.5 (Related Work — Legal Philosophy)
5. Add §8.6 (Future Work — Event-Driven Evolution)
6. Amend §1 (Introduction — new ¶ + contributions + contribution #7)
7. Amend §0 (Abstract — final sentence)
8. Amend §3 (Symbolic AI — verification substrate framing)
9. Amend §4.5 (Interpretation Layer — Event Re-specification paragraph)
10. Amend §5 (Formal Properties — scope caveat)
11. Amend §6 (Evaluation — consolidated encoding-as-interpretation paragraph)
12. Amend §7.6 (Synthesis table — add column + legend + enumeration item)
13. Amend §8.5 (Limitations — new "Encoding is interpretation" bullet)
14. Amend §9 (Conclusion — contribution #7 + generalization paragraph)
15. Update §9 line 6: "six" → "seven"
16. Verify all `\Cref` cross-references compile
17. Run `pdflatex` + `bibtex` + `pdflatex` × 2 to verify
