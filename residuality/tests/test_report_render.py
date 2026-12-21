from __future__ import annotations

import json
from pathlib import Path

from helpers import run_script


def _minimal_state() -> dict:
    return {
        "schema_version": "1.0",
        "project": "demo",
        "created_at": "2026-05-03T08:00:00Z",
        "updated_at": "2026-05-03T08:00:00Z",
        "mode": "analyze",
        "naive_architecture": {
            "summary": "A tiny system.",
            "business_context": "demo",
            "components": [
                {"id": "C01", "name": "API", "kind": "service"},
                {"id": "C05", "name": "Charger device", "kind": "device"},
            ],
            "edges": [
                {"from": "C01", "to": "C05", "kind": "sync", "notes": "unlock|retry"}
            ],
            "assumptions": ["cloud reachable"],
        },
        "user_stack_facts": ["Postgres 14"],
        "stressors": [
            {"id": "S01", "name": "outage", "category": "tech", "novelty": 2, "description": "down"},
            {"id": "S02", "name": "gap", "category": "market", "novelty": 3, "description": "lost"},
        ],
        "attractors_residues": [],
        "residue_stack": [
            {
                "id": "R01",
                "name": "cache",
                "intent": "survive",
                "minimal_change_description": "Cache tokens on C05 when the cloud is unreachable.",
                "applies_to_stressors": ["S01"],
                "stack_fit_citations": ["Postgres 14"],
            }
        ],
        "history": [{"timestamp": "2026-05-03T08:00:00Z", "mode": "analyze"}],
        "contagion": {
            "couplings": [],
            "incidence": [[1, 0]],
            "stressor_coverage": {"S01": 1, "S02": 0},
            "uncovered_stressors": ["S02"],
            "residue_load": {"R01": 1},
            "coupling_matrix": [[0.0]],
            "brittleness_rank": [{"residue_id": "R01", "score": 0.0, "why": ""}],
            "hotspots": [{"residue_id": "R01", "score": 1.0, "reason": "load"}],
            "orphan_residues": [],
        },
        "criticality": {
            "N": 2,
            "K": 1.0,
            "diagnostics": {
                "uncovered_count": 1,
                "uncovered_stressors": ["S02"],
                "orphan_residues": [],
                "max_residue_load": 1,
                "mean_stressor_coverage": 0.5,
                "significant_coupling_count": 0,
                "assumption_count": 1,
            },
            "prompts": [],
            "notes": "Descriptive graph and coverage metrics for this snapshot.",
        },
    }


def test_component_ids_match_after_lowercase(tmp_path: Path) -> None:
    src = tmp_path / "state.json"
    src.write_text(json.dumps(_minimal_state()), encoding="utf-8")
    run_script("report_render.py", ["--in", str(src), "--out-dir", str(tmp_path)])
    after = (tmp_path / "architecture_after.mmd").read_text(encoding="utf-8")
    assert "class C05" in after


def test_mermaid_escapes_pipe_in_edge_notes(tmp_path: Path) -> None:
    src = tmp_path / "state.json"
    src.write_text(json.dumps(_minimal_state()), encoding="utf-8")
    run_script("report_render.py", ["--in", str(src), "--out-dir", str(tmp_path)])
    before = (tmp_path / "architecture_before.mmd").read_text(encoding="utf-8")
    assert "unlock|retry" not in before
    assert "unlock/retry" in before


def test_report_surfaces_uncovered_and_avoids_certification(tmp_path: Path) -> None:
    src = tmp_path / "state.json"
    src.write_text(json.dumps(_minimal_state()), encoding="utf-8")
    run_script("report_render.py", ["--in", str(src), "--out-dir", str(tmp_path)])
    report = (tmp_path / "report.md").read_text(encoding="utf-8")
    assert "Uncovered stressors" in report
    assert "S02" in report
    assert "no deltas required" not in report
    assert "Regime is edge of chaos" not in report
    summary = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert summary["uncovered_stressors"] == ["S02"]
