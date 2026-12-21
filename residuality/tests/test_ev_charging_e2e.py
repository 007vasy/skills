from __future__ import annotations

import json
from pathlib import Path

from helpers import load, run_script

SKILL_ROOT = Path(__file__).resolve().parents[1]
FIXTURE = SKILL_ROOT / "tests" / "fixtures" / "ev_charging.json"

UNCOVERED = ["S10", "S16", "S17", "S20", "S21", "S24", "S28"]
EXPECTED_STACK = {
    "R01", "R02", "R03", "R04", "R05", "R06", "R07",
    "R08", "R09", "R10", "R11", "R12", "R14", "R15",
}


def test_gold_fixture_end_to_end(tmp_path: Path) -> None:
    state = tmp_path / "state.json"
    state.write_text(FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")

    run_script("state_io.py", ["validate", "--in", str(state)])
    run_script("residue_dedupe.py", ["--in", str(state), "--out", str(state)])
    run_script("contagion_matrix.py", ["--in", str(state), "--out", str(state)])
    run_script("criticality_estimate.py", ["--in", str(state), "--out", str(state)])
    run_script("report_render.py", ["--in", str(state), "--out-dir", str(tmp_path)])
    run_script("state_io.py", ["validate", "--in", str(state)])

    payload = load(state)
    stack_ids = {r["id"] for r in payload["residue_stack"]}
    assert stack_ids == EXPECTED_STACK
    names = {r["name"] for r in payload["residue_stack"]}
    for required in (
        "Camera/ALPR fallback identity",
        "Per-minute billing path",
        "Local autonomy",
        "Charge-session observability",
        "Unlock redundancy",
        "Outbox + async reconciliation",
    ):
        assert required in names

    contagion = payload["contagion"]
    assert contagion["uncovered_stressors"] == UNCOVERED
    assert contagion["stressor_coverage"]["S02"] == 1
    assert contagion["stressor_coverage"]["S29"] == 2
    assert contagion["residue_load"]["R02"] == 5
    assert [h["residue_id"] for h in contagion["hotspots"]] == ["R06", "R05", "R08"]
    assert contagion["brittleness_rank"][0]["residue_id"] == "R06"
    assert contagion["holdout"]["uncovered"] == UNCOVERED
    assert contagion["holdout"]["covered_count"] == 0

    crit = payload["criticality"]
    assert crit["N"] == 11
    assert crit["K"] == 1.455
    assert "regime" not in crit

    report = (tmp_path / "report.md").read_text(encoding="utf-8")
    assert "Uncovered stressors" in report
    assert "S10, S16, S17, S20, S21, S24, S28" in report
    assert "no deltas required" not in report
    assert "Regime:" not in report

    after = (tmp_path / "architecture_after.mmd").read_text(encoding="utf-8")
    assert "class C09,C10 hotspot;" in after or "hotspot" in after

    diversity = json.loads(
        run_script("stressor_diversity_check.py", ["--in", str(state)]).stdout
    )
    assert diversity["floors_met"] is True
    assert diversity["missing_categories"] == []
