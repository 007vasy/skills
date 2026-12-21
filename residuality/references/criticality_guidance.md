# Graph and coverage diagnostics

This file defines how `scripts/criticality_estimate.py` reports N, K, and coverage diagnostics. The numbers describe a snapshot. They do not classify a regime, assign a resilience score, or certify that the architecture is finished.

## What the estimator reports

### N — components

Count the entries in `naive_architecture.components[]`. That is N.

### K — average undirected degree

Build the undirected graph from `naive_architecture.edges[]`. Every edge contributes 1 to both endpoints.

```
K = (sum of degrees) / N
```

For a plain undirected graph this equals `2 * |E| / N`. K is a descriptive graph statistic for this snapshot.

### Coverage and coupling diagnostics

After contagion has run, the estimator also reports:

- uncovered stressors (coverage 0)
- orphan residues
- max residue load
- mean stressor coverage (unclamped residue counts)
- count of residue couplings ≥ 0.5
- hold-out coverage, if `stressor_split.holdout` is present
- recorded assumption count

These are prompts for the architect. Uncovered stressors and failed hold-out checks are findings.

## What "frozen" used to mean in this skill

Older notes in this repository used *frozen* in two incompatible ways:

- too few residues / too tightly coupled to a happy path
- heavy coverage / dense controls / rigid and over-controlled

Neither label is computed here. If a practitioner wants Kauffman's frozen / edge / chaotic language as a conversation metaphor, they may use it in prose. The scripts will not stamp it on the state file.

## Diagnostic prompts

When diagnostics show gaps, the script emits `criticality.prompts[]`. The skill surfaces them. It does not auto-apply residues.

Typical prompts:

- uncovered stressors remain — decide scope, residue, or missing assumption
- hold-out stressors uncovered — the stack did not survive unseen stressors
- a residue carries many stressors — ask what happens if it fails
- orphan residues remain — challenge theatre residues

## What the estimator deliberately does NOT do

- It does not predict incident frequency.
- It does not assign a score or a regime label.
- It does not bump a constraint-density number because a `--focus` flag was set.
- It does not look up EV-charging pattern ids to decide whether the system is constrained.
- It does not run simulations.

## When to override

If the user knows their domain better than the snapshot numbers, trust the user. Record the rationale in `open_questions[]`. The diagnostics stay visible; they are not a verdict to defend.
