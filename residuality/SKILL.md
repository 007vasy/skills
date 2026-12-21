---
name: residuality
description: This skill should be used when the user asks to "do a residuality analysis", "apply Residuality Theory", "stress-test this architecture", "find architectural residues", "build a contagion matrix", "what stressors should I worry about", "make this architecture resilient", "Barry O'Reilly residues", or mentions naive vs residual architecture, attractors, edge of chaos, or NKP for software design. Activates for whole-architecture stress reviews; not for line-level code review or single-component refactors.
version: 0.2.0
---

# Residuality Theory for Software Architecture

This skill supports Barry O'Reilly's Residuality Theory as a reflective practice. Take a *naive* architecture, stress-test it against deliberately diverse stressors, derive **attractors** (where the business state ends up if you do nothing) and the smallest **residues** (architectural changes) that survive each attractor, stack the residues, then run **contagion** analysis and a **hold-out** check against stressors withheld from derivation.

The deliverable is a Markdown + Mermaid + JSON report and a persistent `state.json`. The scripts catch mechanical failures (broken provenance, dropped history, uncovered stressors). They do not certify the architecture or replace the architect's judgement. Context moves; the report is a snapshot of assumptions waiting to be broken.

## When to use this skill

**Use it for:**
- Whole-architecture resilience reviews of a new or existing system.
- Auditing a vendor or team architecture proposal before commitment.
- Pre-mortem before a major release or an entry into a new market / region / regulatory regime.

**Do not use it for:**
- Line-level code review or single-component refactors (use `/review` or a code-review subagent).
- Performance tuning of one hot path (use a profiler-driven workflow).
- Generic "is this architecture good?" without a specific system to analyse.

## Read this first — at the top of every run

Always load **`references/watchouts.md`** before doing anything else. It lists the failure modes this skill exists to prevent (boring stressors, residue-as-rewrite, fictional stack, theatre-residues, wall-of-numbers contagion, history overwrite, jargon drift, premature certification).

Also load **`references/theory_primer.md`** once per project to establish vocabulary (stressor / attractor / residue / contagion / hold-out).

## Mode detection

Detect mode from the user's phrasing. Modes compose (`wizard` + focus, etc.).

| Mode | Trigger phrases | Workflow file to load |
|---|---|---|
| `analyze` (default) | "residuality analysis", "stress-test this architecture", "find residues", "make this resilient" | `references/workflow_analyze.md` |
| `wizard` | "walk me through", "interview me", "wizard mode", "I don't know my architecture yet" | `references/workflow_wizard.md` |
| `iterate` | "iterate on", "update the analysis", "new constraints", "redo with X", or a path to an existing `state.json` is supplied | `references/workflow_iterate.md` |
| `contagion-only` | "contagion only", "just compute the matrix", "score these residues", "skip stressor generation" | `references/workflow_contagion_only.md` |
| focus biasing (overlay) | "focus on security", "we care most about cost", "regulatory lens", explicit `--focus <area>` | `references/focus_biasing.md` (apply on top of the chosen workflow) |

## Core loop (always run in this order in `analyze` mode)

1. **Capture naive architecture.** Apply Block A from `references/prompt_templates.md`. Components + edges + business context + assumptions. Populate `user_stack_facts[]` from confirmed tech only — never invent. **Human checkpoint:** the user confirms the stack and assumptions.
2. **Generate stressors and split train / hold-out.** Apply Block B. ≥30 stressors hitting all 9 category floors from `assets/stressor_categories.json`. Record `stressor_split.train` and `stressor_split.holdout`. Diversity diagnostics via `scripts/stressor_diversity_check.py` (category floors; novelty labels are descriptive). **Human checkpoint:** the user sees both lists.
3. **Per train stressor, derive attractor + residue.** Apply Block C then Block D. Residues come from this context and the confirmed stack. The residue library is an optional reflection prompt. Record `assumption_expiry` (what context shift in 6-18 months would silently break the residue). **Human checkpoint:** the user defends minimality.
4. **Stack and dedupe, then freeze.** Apply Block E. Run `scripts/residue_dedupe.py`. Eyeball marginal merges (similarity 0.75-0.85).
5. **Hold-out falsification.** Score withheld stressors against the frozen stack. Do not invent new residues to chase the hold-out set in the same pass.
6. **Contagion analysis.** Apply Block F. Run `scripts/contagion_matrix.py`. Surface `orphan_residues`, `uncovered_stressors`, and hold-out gaps.
7. **Graph and coverage diagnostics.** Apply Block G. Run `scripts/criticality_estimate.py`. Report N, K, and coverage diagnostics. No regime certificate.
8. **Render report.** Apply Block H. Run `scripts/report_render.py --in <state.json> --out-dir ./.residuality/<project>/`. Verify against `references/watchouts.md`.

Save state with `scripts/state_io.py save` between major stages — it appends to `history[]`, checks that prior history and `attractors_residues` were not dropped, and rejects `stack_fit_citations` that are not in `user_stack_facts[]`.

## When to load which reference

| Step in the loop | Reference to load |
|---|---|
| Top of run | `references/watchouts.md` |
| First time on a project | `references/theory_primer.md` |
| Step 1 (naive architecture) | Block A from `prompt_templates.md` |
| Step 2 (stressor generation) | `references/stressor_catalogue.md` + Block B |
| Step 3 (attractor + residue) | Blocks C and D; `references/residue_library.md` only as an optional prompt |
| Step 4 (dedupe) | Block E |
| Step 6 (contagion) | Block F + report-format expectations from `references/report_format.md` |
| Step 7 (diagnostics) | `references/criticality_guidance.md` + Block G |
| Step 8 (render) | `references/mermaid_diagram_guide.md`, `references/report_format.md`, Block H |
| Wizard mode | `references/workflow_wizard.md` + Block I |
| Iterate mode | `references/workflow_iterate.md` + Block J |
| Contagion-only mode | `references/workflow_contagion_only.md` + Block K |
| Any focus bias | `references/focus_biasing.md` + Block L |
| Verification / first-time learning | `references/ev_charging_walkthrough.md` |

## Outputs

Default location `./.residuality/<project-slug>/`:
- `state.json` — full run state (machine-readable; the source of truth for iterate mode).
- `report.md` — human-facing Markdown report.
- `architecture_before.mmd` — Mermaid of the naive architecture.
- `architecture_after.mmd` — Mermaid with residue overlays and hotspot styling.
- `contagion.csv` — full residue × residue coupling matrix.
- `summary.json` — digest (diagnostics, hotspots, uncovered stressors, hold-out).

## State and iteration

The `state.json` schema is at `assets/state_schema.json`. Every save appends a `history[]` entry so prior runs are auditable. **Iterate mode never silently overwrites prior `attractors_residues`** — obsolete residues are marked in `merge_log` (`kept_id` may be null) rather than deleted. `state_io.py save` enforces that on disk.

`user_stack_facts[]` is mandatory before residue derivation. Residues without `stack_fit_citations` are rejected. Citations must be exact entries from `user_stack_facts[]`.

## Verification

`references/ev_charging_walkthrough.md` is the **gold reference**. Running the deterministic scripts on `tests/fixtures/ev_charging.json` (dedupe → contagion → diagnostics → render) should reproduce:

- 14 residues after dedupe; all 9 stressor categories present.
- Residue load: R02 addresses 5 stressors (most-loaded).
- Uncovered stressors: S10, S16, S17, S20, S21, S24, S28.
- Hold-out set equals that uncovered list; hold-out coverage 0/7.
- Hotspots after the corrected load×brittleness pairing: R06, R05, R08.
- Top brittleness: R06 (outbox), coupled to R09 via shared stressors.
- Graph snapshot: N=11, K=1.455.
- Report executive summary lists the 7 uncovered stressors and does not emit a regime label.

The fixture's diversity diagnostics report 2 novelty-5 labels; that is a descriptive note, not a failed certificate. If a script run misses the findings above, investigate before declaring success.

## Bundled resources

- `references/` — theory, workflow per mode, stressor catalogue, residue library, prompt templates, focus biasing, diagnostics guidance, Mermaid + report formatting, EV gold walkthrough, watchouts.
- `scripts/` (Python 3.11+, stdlib only, JSON in/out) — `state_io.py`, `stressor_diversity_check.py`, `residue_dedupe.py`, `contagion_matrix.py`, `criticality_estimate.py`, `report_render.py`.
- `assets/` — `state_schema.json` (JSON Schema 2020-12), `stressor_categories.json` (9 categories with min counts), `report_template.md`, `mermaid_before.tmpl`, `mermaid_after.tmpl`.
- `tests/fixtures/ev_charging.json` — gold EV-charging fixture for verification dry-runs.
- `tests/` — pytest suite, including an end-to-end run of the gold fixture.

Run scripts as `python3 scripts/<name>.py --help` from the skill root for usage. All scripts read/write the state JSON described in `assets/state_schema.json`; chain them via `--in <path> --out <path>` or pipe via stdin/stdout.
