from __future__ import annotations

import json
from pathlib import Path

from helpers import load, run_script


def _valid_state() -> dict:
    return {
        "schema_version": "1.0",
        "project": "demo",
        "created_at": "2026-05-03T08:00:00Z",
        "updated_at": "2026-05-03T08:00:00Z",
        "mode": "analyze",
        "naive_architecture": {
            "summary": "A tiny system.",
            "components": [{"id": "C01", "name": "API", "kind": "service"}],
            "edges": [],
        },
        "user_stack_facts": ["Postgres 14"],
        "stressors": [
            {"id": "S01", "name": "outage", "category": "tech", "novelty": 2, "description": "down"}
        ],
        "attractors_residues": [
            {
                "stressor_id": "S01",
                "attractor": {"name": "lost", "description": "users leave"},
                "residue": {
                    "id": "R01",
                    "name": "cache",
                    "intent": "survive",
                    "minimal_change_description": "cache",
                    "applies_to_stressors": ["S01"],
                    "stack_fit_citations": ["Postgres 14"],
                    "merge_log": [
                        {
                            "kept_id": None,
                            "dropped_id": "R01",
                            "similarity": -1,
                            "reason": "obsolete",
                        }
                    ],
                },
            }
        ],
        "residue_stack": [],
        "history": [{"timestamp": "2026-05-03T08:00:00Z", "mode": "analyze", "note": "init"}],
    }


def test_rejects_citation_not_in_stack_facts(tmp_path: Path) -> None:
    state = _valid_state()
    state["attractors_residues"][0]["residue"]["stack_fit_citations"] = ["NATS JetStream"]
    src = tmp_path / "state.json"
    src.write_text(json.dumps(state), encoding="utf-8")
    proc = run_script("state_io.py", ["validate", "--in", str(src)], check=False)
    assert proc.returncode == 2
    assert "NATS JetStream" in proc.stdout


def test_accepts_null_kept_id_in_merge_log(tmp_path: Path) -> None:
    src = tmp_path / "state.json"
    src.write_text(json.dumps(_valid_state()), encoding="utf-8")
    proc = run_script("state_io.py", ["validate", "--in", str(src)], check=False)
    assert proc.returncode == 0, proc.stdout + proc.stderr


def test_save_refuses_dropped_history(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    run_script("state_io.py", ["init", "--project", "demo", "--path", str(path)])
    prior = load(path)
    prior["history"] = []
    incoming = tmp_path / "incoming.json"
    incoming.write_text(json.dumps(prior), encoding="utf-8")
    proc = run_script(
        "state_io.py",
        ["save", "--in", str(incoming), "--path", str(path), "--note", "drop"],
        check=False,
    )
    assert proc.returncode == 2
    assert "append-only" in proc.stderr.lower() or "history" in proc.stderr.lower()


def test_save_refuses_dropped_attractors(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    state = _valid_state()
    path.write_text(json.dumps(state), encoding="utf-8")
    dropped = dict(state)
    dropped["attractors_residues"] = []
    incoming = tmp_path / "incoming.json"
    incoming.write_text(json.dumps(dropped), encoding="utf-8")
    proc = run_script(
        "state_io.py",
        ["save", "--in", str(incoming), "--path", str(path)],
        check=False,
    )
    assert proc.returncode == 2
    assert "attractors_residues" in proc.stderr


def test_save_appends_history_when_prior_preserved(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    run_script("state_io.py", ["init", "--project", "demo", "--path", str(path)])
    prior = load(path)
    incoming = tmp_path / "incoming.json"
    incoming.write_text(json.dumps(prior), encoding="utf-8")
    run_script("state_io.py", ["save", "--in", str(incoming), "--path", str(path), "--note", "ok"])
    saved = load(path)
    assert len(saved["history"]) == 2
    assert saved["history"][0]["note"] == "init"
    assert saved["history"][1]["note"] == "ok"
