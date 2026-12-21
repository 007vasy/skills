#!/usr/bin/env python3
"""Descriptive graph and coverage diagnostics.

Reports honest structural numbers for the residue-augmented architecture:
  - N: number of components in naive_architecture.components
  - K: average undirected degree of the naive architecture graph
  - coverage / load / coupling / hold-out diagnostics from contagion

These numbers describe the current snapshot. They do not classify a regime,
assign a resilience score, or prescribe catalogue residues.

Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

COUPLING_SIGNIFICANT = 0.5


def compute_N(state: dict) -> int:
    return len((state.get("naive_architecture") or {}).get("components") or [])


def compute_K(state: dict) -> float:
    """Average undirected degree of naive_architecture edges. Descriptive only."""
    arch = state.get("naive_architecture") or {}
    components = arch.get("components") or []
    if not components:
        return 0.0
    comp_ids = {c["id"] for c in components}
    degree: dict[str, float] = defaultdict(float)
    for e in arch.get("edges") or []:
        if e.get("from") in comp_ids and e.get("to") in comp_ids:
            degree[e["from"]] += 1.0
            degree[e["to"]] += 1.0
    total = sum(degree.values())
    return round(total / len(components), 3)


def significant_coupling_count(state: dict) -> int:
    matrix = ((state.get("contagion") or {}).get("coupling_matrix")) or []
    count = 0
    for i, row in enumerate(matrix):
        for j, w in enumerate(row):
            if i < j and float(w) >= COUPLING_SIGNIFICANT:
                count += 1
    return count


def build_diagnostics(state: dict) -> dict:
    contagion = state.get("contagion") or {}
    coverage = contagion.get("stressor_coverage") or {}
    residue_load = contagion.get("residue_load") or {}
    uncovered = list(contagion.get("uncovered_stressors") or [
        sid for sid, c in coverage.items() if c == 0
    ])
    orphans = list(contagion.get("orphan_residues") or [])
    loads = list(residue_load.values())
    cover_vals = list(coverage.values())
    holdout = contagion.get("holdout")
    diagnostics = {
        "naive_edge_count": len((state.get("naive_architecture") or {}).get("edges") or []),
        "assumption_count": len((state.get("naive_architecture") or {}).get("assumptions") or []),
        "stressor_count": len(state.get("stressors") or []),
        "residue_count": len(state.get("residue_stack") or []),
        "uncovered_stressors": uncovered,
        "uncovered_count": len(uncovered),
        "orphan_residues": orphans,
        "max_residue_load": max(loads) if loads else 0,
        "mean_stressor_coverage": round(sum(cover_vals) / len(cover_vals), 3) if cover_vals else 0.0,
        "significant_coupling_count": significant_coupling_count(state),
    }
    if holdout:
        diagnostics["holdout_uncovered"] = list(holdout.get("uncovered") or [])
        diagnostics["holdout_covered_count"] = int(holdout.get("covered_count") or 0)
        diagnostics["holdout_count"] = int(holdout.get("holdout_count") or 0)
    return diagnostics


def diagnostic_prompts(diagnostics: dict) -> list[dict]:
    """Reflection prompts grounded in the diagnostics. Not auto-applied deltas."""
    prompts: list[dict] = []
    uncovered = diagnostics.get("uncovered_stressors") or []
    if uncovered:
        prompts.append({
            "action": (
                "Uncovered stressors remain: "
                + ", ".join(uncovered)
                + ". Decide whether each is out of scope, needs a residue, or reveals a missing assumption."
            ),
            "kind": "coverage_gap",
        })
    holdout_uncovered = diagnostics.get("holdout_uncovered") or []
    if holdout_uncovered:
        prompts.append({
            "action": (
                "Hold-out stressors with no residue coverage: "
                + ", ".join(holdout_uncovered)
                + ". The residue stack did not cover these unseen stressors."
            ),
            "kind": "holdout_gap",
        })
    if diagnostics.get("orphan_residues"):
        prompts.append({
            "action": "Orphan residues remain: " + ", ".join(diagnostics["orphan_residues"])
            + ". Challenge or retire theatre residues.",
            "kind": "orphan",
        })
    if diagnostics.get("max_residue_load", 0) >= 4:
        prompts.append({
            "action": (
                f"A residue carries {diagnostics['max_residue_load']} stressors. "
                "Ask what happens to the business if that residue fails."
            ),
            "kind": "load",
        })
    return prompts


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Compute descriptive graph and coverage diagnostics")
    p.add_argument("--in", dest="in_", default="-", help="path to state.json or '-'")
    p.add_argument("--out", default="-", help="path to write updated state.json or '-'")
    args = p.parse_args(argv)

    if args.in_ and args.in_ != "-":
        state = json.loads(Path(args.in_).read_text(encoding="utf-8"))
    else:
        state = json.loads(sys.stdin.read())

    N = compute_N(state)
    K = compute_K(state)
    diagnostics = build_diagnostics(state)
    prompts = diagnostic_prompts(diagnostics)

    state["criticality"] = {
        "N": N,
        "K": K,
        "diagnostics": diagnostics,
        "prompts": prompts,
        "notes": (
            "Descriptive graph and coverage metrics for this snapshot. "
            "They do not certify a regime or replace architectural judgement."
        ),
    }

    text = json.dumps(state, indent=2) + "\n"
    if args.out == "-":
        sys.stdout.write(text)
    else:
        Path(args.out).write_text(text, encoding="utf-8")
    print(
        f"diagnostics: N={N} K={K} uncovered={diagnostics['uncovered_count']} "
        f"orphans={len(diagnostics['orphan_residues'])} prompts={len(prompts)}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
