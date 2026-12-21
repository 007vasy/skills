from __future__ import annotations

import json
from pathlib import Path

from helpers import load, run_script


def test_criticality_emits_diagnostics_not_regime(tmp_path: Path, ev_fixture: dict) -> None:
    src = tmp_path / "state.json"
    mid = tmp_path / "deduped.json"
    contagion = tmp_path / "contagion.json"
    out = tmp_path / "crit.json"
    src.write_text(json.dumps(ev_fixture), encoding="utf-8")
    run_script("residue_dedupe.py", ["--in", str(src), "--out", str(mid)])
    run_script("contagion_matrix.py", ["--in", str(mid), "--out", str(contagion)])
    run_script("criticality_estimate.py", ["--in", str(contagion), "--out", str(out)])
    crit = load(out)["criticality"]
    assert "regime" not in crit
    assert "P" not in crit
    assert crit["N"] == 11
    assert crit["K"] == 1.455
    assert crit["diagnostics"]["uncovered_count"] == 7
    text = json.dumps(crit)
    assert "per_minute_billing_path" not in text
    assert "frozen" not in text
    assert "chaotic" not in text
    assert '"regime"' not in text


def test_focus_does_not_change_diagnostics(tmp_path: Path, ev_fixture: dict) -> None:
    base = dict(ev_fixture)
    focused = dict(ev_fixture)
    focused["focus"] = ["security", "safety"]
    results = []
    for i, state in enumerate((base, focused)):
        src = tmp_path / f"s{i}.json"
        mid = tmp_path / f"d{i}.json"
        contagion = tmp_path / f"c{i}.json"
        out = tmp_path / f"k{i}.json"
        src.write_text(json.dumps(state), encoding="utf-8")
        run_script("residue_dedupe.py", ["--in", str(src), "--out", str(mid)])
        run_script("contagion_matrix.py", ["--in", str(mid), "--out", str(contagion)])
        run_script("criticality_estimate.py", ["--in", str(contagion), "--out", str(out)])
        results.append(load(out)["criticality"])
    assert results[0]["K"] == results[1]["K"]
    assert results[0]["diagnostics"]["uncovered_count"] == results[1]["diagnostics"]["uncovered_count"]


def test_diversity_does_not_fail_on_novelty_alone(tmp_path: Path, ev_fixture: dict) -> None:
    src = tmp_path / "state.json"
    src.write_text(json.dumps(ev_fixture), encoding="utf-8")
    proc = run_script("stressor_diversity_check.py", ["--in", str(src), "--strict"])
    report = json.loads(proc.stdout)
    assert report["black_swan_count"] == 2
    assert report["floors_met"] is True
    assert "passes" not in report
    assert "boring_score" not in report
