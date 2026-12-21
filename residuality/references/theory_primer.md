# Residuality Theory — primer

Load this once at the start of any new project. Skip on `iterate` if a state file already exists.

## The one-paragraph version

Most software architecture pretends the future is knowable: gather requirements, design, build, ship. Residuality Theory (Barry O'Reilly) starts from the opposite assumption — that the system you ship will meet stressors nobody listed, including ones nobody could have listed. The deeper lesson is that context keeps moving and cannot be reduced to a static structure. Stressors, attractors, and residues are tools for reflective practice: they provoke architectural thinking. They are not a certificate.

Instead of trying harder to predict, you stress-test the *naive* architecture against deliberately diverse stressors, observe which **attractors** (stable states the business gets pulled into when the stressor hits) emerge, and add the smallest possible **residues** (architectural changes) that let the system survive each attractor. Then you check the residues against each other — **contagion** analysis — and test the frozen stack against stressors that were withheld from derivation.

## Vocabulary

**Naive architecture.** What you would draw on a whiteboard if a non-engineer asked "how does it work?". The pre-stress design. Honest about its assumptions, free of resilience patterns added on reflex.

**Stressor.** Any external event that perturbs the system. Not just outages — also regulatory changes, market shifts, social engineering, cable theft, leap seconds, a key engineer leaving. The point is *diversity* and *unexpectedness*. Stressors come from 9 categories (see `stressor_catalogue.md`).

**Attractor.** Where the business state ends up when the stressor hits and you do nothing. Always described from the *business* side, not the tech side. Not "the database fails" but "we lose every payment that arrived in the last 90 seconds and customers see double-charges".

**Residue.** The smallest architectural change that lets the business survive the attractor. Minimality is non-negotiable. If your residue requires replacing a component, you have written down another attractor by accident — go back. Residues should fit in 1–3 sentences and have an obvious implementation hint.

**Residue stack.** The collection of residues across all stressors, deduped (because one residue often addresses several stressors). The stack *is* the resilient architecture.

**Contagion.** When two residues touch the same component or share a hidden assumption, a stressor that breaks one can cascade into the other. The contagion matrix surfaces these couplings; the brittleness rank surfaces the worst ones.

**Incidence matrix.** Rows are residues, columns are stressors. Cell `(r, s)` = 1 if residue `r` addresses stressor `s`. Used to compute residue load (how many stressors each residue carries) and stressor coverage (how well each stressor is addressed).

**Coupling matrix.** Rows and columns are residues. Cell `(i, j)` is a 0–1 score of how likely residue `i` failing causes residue `j` to fail. Comes from shared components, shared assumptions, and explicit `couplings[]` entries.

**Graph and coverage diagnostics.** **N** = number of components. **K** = average undirected degree of the naive architecture graph. Coverage, residue load, uncovered stressors, and hold-out survival describe the current snapshot. These numbers do not classify a regime and do not replace judgement. See `criticality_guidance.md`.

**Hold-out stressors.** A subset of stressors withheld from residue derivation. After the stack is frozen, ask whether those unseen stressors still leave the business standing. In-sample coverage of the same list used to invent residues is not a survival test.

## The loop (canonical, in order)

1. **Capture naive architecture.** Components, edges, business context, assumptions. No resilience theatre. What is *actually* there today (or in the proposal).
2. **Generate stressors.** ≥30, diverse across all 9 categories, including black-swan / absurd entries. Hit the floors in `stressor_catalogue.md`. Split into a train set and a hold-out set before deriving residues.
3. **Human checkpoint.** The architect reviews the train stressors, names the business attractors they care about, and confirms assumptions.
4. **Per train stressor, derive attractor + residue.** Attractor first; then the smallest residue that survives it, from this context. Cite a `user_stack_facts` entry, or ask the user. Record what context shift would expire the residue.
5. **Stack and dedupe.** Many residues collapse together. `scripts/residue_dedupe.py` proposes merges; a human confirms marginal ones.
6. **Freeze the stack and test hold-out stressors.** Unseen stressors are scored against the frozen stack. Gaps are findings, not a reason to quietly fit the hold-out set.
7. **Contagion analysis.** Build the incidence + coupling matrices, surface hotspots, brittleness rank, orphan residues, and uncovered stressors.
8. **Graph and coverage diagnostics.** Report N, K, coverage gaps, and hold-out results. Do not emit a regime certificate.
9. **Render report.** Markdown + before/after Mermaid + CSV + JSON summary, with run-log diff if iterating.

## Three rules nobody breaks

1. **Business-first language.** Stressors and attractors are written so a non-engineer can engage. Tech detail goes in residues.
2. **Minimal residues from this context.** Smallest viable change derived from the attractor and the confirmed stack. The residue library is an optional prompt after that thinking, never the starting catalogue.
3. **No fictional stack.** Every residue cites at least one `user_stack_facts` entry. If you can't, ask — don't invent.

## Source material

- Barry O'Reilly, *Residues: Time, Change, and Uncertainty in Software Architecture* (Leanpub).
- GOTO Copenhagen 2025 talk — EV charging worked example begins ~29:06; contagion ~38:39.
- Earlier deck with incidence-matrix examples: https://www.jfokus.se/jfokus22-preso/Residuality-Theory.pdf
- Stuart Kauffman's NKP model as a conversational metaphor for coupling; this skill reports descriptive graph statistics rather than regime labels.
