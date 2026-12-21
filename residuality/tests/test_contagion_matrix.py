from __future__ import annotations

import json
from pathlib import Path

from helpers import load, run_script


def _state(residues, stressors, couplings=None, split=None) -> dict:
    state = {
        "residue_stack": residues,
        "stressors": stressors,
        "contagion": {"couplings": couplings or []},
    }
    if split:
        state["stressor_split"] = split
    return state


def test_hotspot_uses_each_residue_own_brittleness(tmp_path: Path) -> None:
    """Regression: sorting brittleness in place before zip paired the wrong scores."""
    residues = [
        {
            "id": "R01",
            "name": "low load high coupling",
            "intent": "a",
            "minimal_change_description": "a",
            "applies_to_stressors": ["S01"],
            "stack_fit_citations": ["fact"],
        },
        {
            "id": "R02",
            "name": "high load low coupling",
            "intent": "b",
            "minimal_change_description": "b",
            "applies_to_stressors": ["S02", "S03", "S04", "S05", "S06"],
            "stack_fit_citations": ["fact"],
        },
        {
            "id": "R03",
            "name": "coupled to R01",
            "intent": "c",
            "minimal_change_description": "c",
            "applies_to_stressors": ["S01"],
            "stack_fit_citations": ["fact"],
        },
    ]
    stressors = [{"id": f"S0{i}", "name": f"s{i}"} for i in range(1, 7)]
    couplings = [
        {"from_residue": "R01", "to_residue": "R03", "weight": 0.9, "reason": "shared path"}
    ]
    src = tmp_path / "in.json"
    dst = tmp_path / "out.json"
    src.write_text(json.dumps(_state(residues, stressors, couplings)), encoding="utf-8")
    run_script("contagion_matrix.py", ["--in", str(src), "--out", str(dst)])
    contagion = load(dst)["contagion"]
    by_id = {b["residue_id"]: b["score"] for b in contagion["brittleness_rank"]}
    # R02 has the highest load but almost no coupling; R01 has load 1 and a 0.9 coupling.
    # After the zip fix, R01's hotspot score must use R01's own brittleness, not R02's.
    r01 = next(h for h in contagion["hotspots"] if h["residue_id"] == "R01")
    assert r01["score"] == round(1 * by_id["R01"], 4)
    if any(h["residue_id"] == "R02" for h in contagion["hotspots"]):
        r02 = next(h for h in contagion["hotspots"] if h["residue_id"] == "R02")
        assert r02["score"] == round(5 * by_id["R02"], 4)
        assert r02["score"] != round(5 * by_id["R01"], 4)


def test_hotspots_sorted_numerically(tmp_path: Path) -> None:
    residues = []
    stressors = []
    # Build residues whose load*brittleness scores include 9.x and 10.x so a
    # lexicographic sort on the reason string would mis-order them.
    for i, residue_load in enumerate([10, 9, 8, 2], start=1):
        sid = [f"S{n:02d}" for n in range(1, residue_load + 1)]
        residues.append({
            "id": f"R{i:02d}",
            "name": f"r{i}",
            "intent": "x",
            "minimal_change_description": "x",
            "applies_to_stressors": sid,
            "stack_fit_citations": ["fact"],
        })
    stressors = [{"id": f"S{n:02d}", "name": f"s{n}"} for n in range(1, 11)]
    couplings = [
        {"from_residue": "R01", "to_residue": "R02", "weight": 0.9, "reason": "a"},
        {"from_residue": "R02", "to_residue": "R03", "weight": 0.9, "reason": "b"},
        {"from_residue": "R03", "to_residue": "R04", "weight": 0.9, "reason": "c"},
        {"from_residue": "R01", "to_residue": "R04", "weight": 0.8, "reason": "d"},
    ]
    src = tmp_path / "in.json"
    dst = tmp_path / "out.json"
    src.write_text(json.dumps(_state(residues, stressors, couplings)), encoding="utf-8")
    run_script("contagion_matrix.py", ["--in", str(src), "--out", str(dst)])
    scores = [h["score"] for h in load(dst)["contagion"]["hotspots"]]
    assert scores == sorted(scores, reverse=True)


def test_coverage_is_unclamped_and_uncovered_listed(tmp_path: Path) -> None:
    residues = [
        {
            "id": "R01",
            "name": "one",
            "intent": "a",
            "minimal_change_description": "a",
            "applies_to_stressors": ["S01", "S02"],
            "stack_fit_citations": ["fact"],
        },
        {
            "id": "R02",
            "name": "two",
            "intent": "b",
            "minimal_change_description": "b",
            "applies_to_stressors": ["S02"],
            "stack_fit_citations": ["fact"],
        },
    ]
    stressors = [{"id": "S01"}, {"id": "S02"}, {"id": "S03"}]
    src = tmp_path / "in.json"
    dst = tmp_path / "out.json"
    src.write_text(json.dumps(_state(residues, stressors)), encoding="utf-8")
    proc = run_script("contagion_matrix.py", ["--in", str(src), "--out", str(dst)])
    contagion = load(dst)["contagion"]
    assert contagion["stressor_coverage"]["S01"] == 1
    assert contagion["stressor_coverage"]["S02"] == 2
    assert contagion["stressor_coverage"]["S03"] == 0
    assert contagion["uncovered_stressors"] == ["S03"]
    assert "uncovered stressors" in proc.stderr


def test_strict_fails_on_uncovered_and_orphans(tmp_path: Path) -> None:
    residues = [
        {
            "id": "R01",
            "name": "orphan",
            "intent": "a",
            "minimal_change_description": "a",
            "applies_to_stressors": [],
            "stack_fit_citations": ["fact"],
        }
    ]
    stressors = [{"id": "S01"}]
    src = tmp_path / "in.json"
    dst = tmp_path / "out.json"
    src.write_text(json.dumps(_state(residues, stressors)), encoding="utf-8")
    proc = run_script(
        "contagion_matrix.py",
        ["--in", str(src), "--out", str(dst), "--strict"],
        check=False,
    )
    assert proc.returncode == 2
    contagion = load(dst)["contagion"]
    assert contagion["orphan_residues"] == ["R01"]
    assert contagion["uncovered_stressors"] == ["S01"]


def test_holdout_scored_against_frozen_stack(tmp_path: Path) -> None:
    residues = [
        {
            "id": "R01",
            "name": "one",
            "intent": "a",
            "minimal_change_description": "a",
            "applies_to_stressors": ["S01"],
            "stack_fit_citations": ["fact"],
        }
    ]
    stressors = [{"id": "S01"}, {"id": "S02"}]
    split = {"train": ["S01"], "holdout": ["S02"]}
    src = tmp_path / "in.json"
    dst = tmp_path / "out.json"
    src.write_text(json.dumps(_state(residues, stressors, split=split)), encoding="utf-8")
    run_script("contagion_matrix.py", ["--in", str(src), "--out", str(dst)])
    holdout = load(dst)["contagion"]["holdout"]
    assert holdout["uncovered"] == ["S02"]
    assert holdout["covered_count"] == 0
