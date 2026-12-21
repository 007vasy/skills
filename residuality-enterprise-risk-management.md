# Residuality Theory for Enterprise Risk Management

## A practitioner playbook for the risks your register misses

Every enterprise has a risk register. It is full of the risks you already know: the audit findings, the recurring near-misses, the things the last incident taught you. This playbook is for everything else — **the unlisted and the un-listable**. In Residuality Theory, the highest-value stressors are defined precisely as the ones that "would not appear in any standard risk register."

The method is simple to state:

1. Describe the business as it naively is — no mitigation theatre.
2. Bombard that description with diverse, surprising risk events.
3. For each event, write where the business ends up if leadership does nothing — then the *smallest* control that lets you survive it.
4. Stack and dedupe the controls, hunt for hidden correlations between them, and read off how resilient the enterprise actually is.

What survives that bombardment — the **residue** — is your real resilience posture. Not the controls you claim; the controls that hold.

This complements routine risk logging. It does not replace it. Keep the register; use this to find what the register cannot see.

---

## The core translation table

This is the intellectual spine of the method. Every term below is Residuality Theory vocabulary, glossed for enterprise risk.

| Residuality term | Enterprise-risk meaning |
|---|---|
| **Naive architecture** | The naive operating model — how the enterprise creates and captures value today: value chain, core functions, critical dependencies, and the *stated assumptions* holding it together. No mitigation theatre. |
| **Stressor** | A risk event that perturbs the enterprise. Deliberately diverse and unexpected — beyond the standard risk register. Drawn from the 9 categories. |
| **Attractor** | Where the business ends up **if the risk hits and leadership does nothing** — described in business terms (revenue, customers, licence-to-operate, reputation), not mechanism. |
| **Residue** | The **smallest control / capability / mitigation** that lets the enterprise survive that attractor. Minimality is non-negotiable — if it requires re-founding a division, that's another attractor, not a residue. |
| **Residue stack** | The deduped **control portfolio** — one control usually covers many risks. The stack *is* the enterprise's real resilience posture. |
| **Contagion** | **Correlated / systemic risk**: two controls that lean on the same dependency or the same hidden assumption fail together. Surfaces cascade paths before they bite. |
| **Incidence matrix** | Risks × controls — coverage (which risks are under-covered) and control load (which controls carry too much). |
| **Coupling matrix** | Control × control brittleness — worst hidden couplings ranked. |
| **Orphan residue** | A control that maps to no live risk — **risk theatre**; challenge or retire it. |
| **Graph and coverage diagnostics** | Descriptive reads of the control portfolio: uncovered risks, overloaded controls, orphan controls, shared dependencies. These numbers do not stamp a regime verdict. |

---

## The 7-step process

### Step 1 — Frame the naive operating model

**Goal.** Write down how the enterprise actually works today, in plain business language, so there is something concrete to stress.

**How.**
- Sketch the value chain: where money, goods, patients, or customers flow in and out.
- List the core functions that keep that flow alive (e.g. order intake, credit approval, production line 2, discharge planning).
- Name the critical dependencies — internal (a shared team, a single facility) and external (a supplier, a regulator, a payment network).
- Capture the load-bearing assumptions out loud: "the regulator's rules change annually, not weekly"; "our top customer stays under 20% of revenue"; "the night shift can always reach the duty manager."

**Output.** A one-to-two page naive operating model: value chain, functions, dependencies, stated assumptions.

**Watch-out.** Don't pre-load it with existing mitigations. The naive model describes what is actually there — the business as built, not the business as insured. If you bake controls in now, the stressors can't find the gaps those controls are supposed to cover.

---

### Step 2 — Generate diverse risk stressors

**Goal.** Assemble a stressor set broad and strange enough to escape the familiar risk register.

**How.**
- Aim for **at least 30 stressors**, spread across all 9 categories (table below).
- Include **at least 3 black swans** — events that would not appear in any standard risk register.
- Keep average novelty high: for each candidate, ask "is this already on a register somewhere in this company?" If yes, it earns its place only by covering a category gap.
- Write each stressor as one concrete sentence, in business language, with a specific trigger — not "supplier risk" but "our sole-source packaging supplier is acquired by our largest competitor."

**Output.** A numbered stressor list, each tagged with a category and a novelty score (1–5).

**Watch-out.** Boring, already-known stressors. If the list reads like last year's register, you have spent the effort and bought nothing — the whole point of the exercise is the events nobody has written down yet.

---

### Step 3 — Derive attractor + residue per stressor

**Goal.** For every stressor, know the do-nothing outcome and the smallest control that changes it.

**How.**
- Take one stressor at a time.
- **First** write the attractor: if this hits and leadership does nothing, where does the business end up? Express it in revenue, customers, licence-to-operate, reputation — never in mechanism ("we lose the regional market within two quarters," not "the system fails over incorrectly").
- **Then** write the residue: the single smallest control, capability, or mitigation that lets the enterprise survive that attractor.
- Record what each residue *leans on* — the dependency or assumption it needs to work.

**Output.** One stressor → attractor → residue card per stressor (template below).

**Watch-out.** A "residue" that is really a rewrite or a re-founding — "restructure the division," "replace the ERP," "rebuild the brand." That isn't a control; it's a hidden second attractor you've smuggled in as a solution. If surviving requires it, split it out and find the genuinely minimal move.

**Attractor before residue, always.** Naming the do-nothing end-state first keeps the control honest — sized to the actual consequence, not to the anxiety.

---

### Step 4 — Stack & dedupe into a control portfolio

**Goal.** Collapse the raw residue list into the real control portfolio — the residue stack.

**How.**
- Group residues that are the same control wearing different names ("manual approval fallback" for stressor 7 and "human sign-off path" for stressor 19 are one control).
- For each surviving control, list the **union of risks it covers** — that union is its proof of coverage and its business case.
- Assign one owner per control.
- Expect the deduped stack to be far smaller than the raw list — commonly a third to a half the size. That shrinkage is the finding: a few good controls carry most of the risk.

**Output.** The control portfolio: one row per control, with risks covered, owner, and the dependency it leans on.

**Watch-out.** Keeping near-duplicates separate. Two 90%-overlapping controls means split ownership, split budget, and a coupling you haven't admitted. Merge aggressively; note residual differences in the merged control's notes.

---

### Step 5 — Run contagion / systemic-risk analysis

**Goal.** Find the controls that fail together, the risks nothing covers, and the controls covering nothing.

**How.**
- Build the **incidence matrix** (risks × controls): which risks are covered by only one control (under-covered), and which controls carry a disproportionate share of the portfolio (overloaded).
- Build the **coupling matrix** (control × control): flag every pair that leans on the same dependency or the same hidden assumption — the same key person, the same site, the same vendor, the same "the regulator gives us 90 days" belief.
- Rank the couplings by brittleness and name the **top cascade path in one plain sentence** (e.g. "If the shared logistics hub floods, four of our six continuity controls fail simultaneously").
- Surface **orphan residues** — controls mapping to no live risk. That is risk theatre: challenge each one, and retire it or find the risk it actually serves.

**Output.** The two matrices, a ranked coupling list, a named top cascade path, an orphan list, and an under-covered-risk list.

**Watch-out.** A wall of numbers with no narrative. Matrices persuade analysts; sentences persuade boards. Always translate the worst coupling into a story a non-specialist can repeat.

---

### Step 6 — Read coverage, coupling, and hold-out gaps

**Goal.** Describe how the control portfolio actually behaves under the stressor set, including stressors withheld from control design.

**How.**
- List risks nothing covers. An uncovered risk is a finding, not a rounding error.
- List controls that carry a disproportionate share of the portfolio, and shared dependencies that would fail several controls at once.
- If a hold-out set of risks was withheld while controls were designed, score those unseen risks against the frozen control portfolio. In-sample coverage of the same list used to invent controls is not a survival test.
- If practitioners still want Kauffman language as a conversation metaphor, they may talk about rigidity versus cascade in prose. Do not treat "frozen" as both "too few controls" and "too many controls" — those older notes in this repository contradicted each other. Prefer the uncovered-risk and shared-dependency lists.

**Output.** A one-paragraph diagnostic: uncovered risks, worst couplings, hold-out gaps, and two or three questions for leadership.

**Watch-out.** Declaring a verdict on too little data, or treating a clean coverage number as a certificate. Ten stressors and five controls cannot tell you how the enterprise survives the next context shift.

---

### Step 7 — Produce and cadence the deliverable

**Goal.** Turn the analysis into a living artefact leadership actually uses.

**How.**
- Assemble four pieces: the **risk register view** (risk → attractor → control), the **control portfolio**, the **contagion / heat view** (top couplings, orphans, under-covered risks, hold-out gaps), and the **open questions** leadership still has to answer.
- Set a re-run cadence — quarterly or semi-annual for most enterprises.
- Define trigger events that force a fresh pass regardless of cadence: entering a new market, M&A activity, new regulation, a major incident, loss of a critical dependency.
- Assign an owner for the artefact itself, not just for individual controls.

**Output.** The full deliverable, a cadence date, and a written trigger list.

**Watch-out.** A one-off exercise that goes stale. A residue stack from eighteen months ago describes a company that no longer exists. The value is in the rhythm: stale attractors are more dangerous than no attractors, because they carry false confidence.

---

## The 9 stressor categories

Draw stressors from all nine. One vivid enterprise example each:

| Category | Example stressor |
|---|---|
| **Regulatory / legal** | A regulator mandates a new pricing model mid-quarter, effective in 30 days. |
| **Market / competitive** | A competitor launches an equivalent offer at half price — or a celebrity mention spikes demand 50×. |
| **Technical / infrastructure** | The core transaction system is unavailable during a regional peak. |
| **Human / organisational** | The only person who understands a critical process resigns with two weeks' notice. |
| **Adversarial / abuse** | A social-engineered employee authorises a fraudulent payout; a departed insider still holds live access. |
| **Physical / environmental** | Flooding takes out a regional site; vandalism disables field equipment across a territory. |
| **Supply chain / vendor** | The sole-source supplier is acquired by a rival; a critical vendor raises its price 10× on 30 days' notice. |
| **Scale / load** | One client grows to 100× the median and strains every shared process built for the average. |
| **Time / lifecycle** | A "temporary" exception is still running after 3 years and nobody owns it; a critical licence renewal quietly lapses. |

> **Black swan rule:** at least 3 stressors must be events that "would not appear in any standard risk register" — e.g. a national news segment alleges a safety issue with your product (true or not); a geopolitical event closes an entire operating region overnight.

---

## Copy-pasteable templates

### 1. Stressor → attractor → residue card (one risk per card)

```markdown
## Stressor S-__: <one concrete sentence, business language>
- **Category:** <one of the 9>
- **Novelty (1–5):** <5 = would not appear in any standard risk register>

**Attractor (do-nothing business end-state):**
<Where the business ends up if leadership does nothing — revenue,
customers, licence-to-operate, reputation. No mechanism.>

**Residue (smallest control that survives it):**
<The single smallest control / capability / mitigation. If it
requires re-founding a division, that's another attractor.>

**Leans on (dependency / assumption):**
<What this control needs to be true in order to work.>
```

### 2. Control portfolio row

```markdown
| Control | Risks covered | Owner | Leans on (dependency / assumption) | Notes |
|---|---|---|---|---|
| <control name> | S-03, S-11, S-24 | <named person/role> | <shared dependency or assumption> | <merge history, residual gaps> |
```

### 3. Risk register column header line

```markdown
| Risk | Category | Novelty | Attractor (do-nothing) | Control (residue) | Owner | Contagion links |
```

---

## Reuse existing assets

- **Optional control prompts:** `residuality/references/residue_library.md` holds named minimal software-oriented patterns. Some translate into enterprise terms (a manual override with review is a manual override with review). **Derive the control from this enterprise's attractor and operating model first.** The library is an optional prompt afterwards, not a catalogue to match.
- **Mechanised passes:** the skill's Python scripts can catch mechanical gaps in steps 2, 4, 5, and 6 — `residuality/scripts/stressor_diversity_check.py` (step 2), `residue_dedupe.py` (step 4), `contagion_matrix.py` (step 5), `criticality_estimate.py` (step 6). They report coverage and graph diagnostics. They do not certify the enterprise.
- **One honest caveat:** N, K, and coverage counts describe a snapshot. They are not a predicted incident rate and not a substitute for leadership judgement.

---

## Three rules that anchor the discipline

1. **Business-first language.** Stressors and attractors must read so a non-specialist can engage with them; mechanism detail lives inside the control, not in the risk statement.
2. **Minimal residues.** Always the smallest viable control, derived from this enterprise's attractor. Catalogue patterns are optional prompts after that thinking.
3. **No fictional controls.** Every control must be something the enterprise can actually field. If you can't name how it would be stood up and who would own it, that's a gap to flag — not a control to claim.

---

## Source note

This playbook adapts **Barry O'Reilly's Residuality Theory** — developed for software architecture, and set out in his book *Residues: Time, Change, and Uncertainty in Software Architecture* and his GOTO Copenhagen 2025 talk — to enterprise risk management. Context moves; a residue stack from eighteen months ago describes a company that no longer exists. All theory herein is O'Reilly's; only the enterprise framing is adapted.
