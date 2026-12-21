#!/usr/bin/env python3
"""Stressor diversity diagnostics.

Reads a state JSON (or a stand-alone {stressors: [...]} JSON) and reports:
  - category_coverage:  count per category
  - missing_categories: categories below their min_count floor
  - novelty_average:    average of self-assigned novelty labels (descriptive)
  - black_swan_count:   stressors labelled novelty == 5 (descriptive)
  - suggestions:        textual hints about what to add

Category floors and list size are structural prompts. Self-assigned novelty
scores are reported, never used as a pass/fail certificate.

With --strict, exits non-zero if category floors fail or the list has fewer
than 30 stressors.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPTS_DIR.parent
CATEGORIES_PATH = SKILL_ROOT / "assets" / "stressor_categories.json"
BLACK_SWAN_FLOOR = 3
MIN_STRESSORS = 30


def load_categories() -> dict:
    return json.loads(CATEGORIES_PATH.read_text(encoding="utf-8"))


def read_input(in_arg: str | None) -> dict:
    if in_arg and in_arg != "-":
        return json.loads(Path(in_arg).read_text(encoding="utf-8"))
    return json.loads(sys.stdin.read())


def extract_stressors(payload: dict) -> list[dict]:
    if "stressors" in payload and isinstance(payload["stressors"], list):
        return payload["stressors"]
    raise SystemExit("input JSON must have a top-level 'stressors' array")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Stressor diversity diagnostics")
    p.add_argument("--in", dest="in_", default="-", help="path to state.json or '-' for stdin")
    p.add_argument("--out", default="-", help="path to write report JSON or '-' for stdout")
    p.add_argument("--strict", action="store_true",
                   help="exit non-zero if category floors fail or fewer than 30 stressors")
    args = p.parse_args(argv)

    payload = read_input(args.in_)
    stressors = extract_stressors(payload)

    cat_doc = load_categories()
    cat_meta = {c["id"]: c for c in cat_doc["categories"]}

    coverage = {cid: 0 for cid in cat_meta.keys()}
    for s in stressors:
        cat = s.get("category")
        if cat in coverage:
            coverage[cat] += 1
        else:
            coverage.setdefault(cat or "<unknown>", 0)
            coverage[cat or "<unknown>"] += 1

    missing = [cid for cid, meta in cat_meta.items() if coverage.get(cid, 0) < meta["min_count"]]
    novelty_avg = round(sum(int(s.get("novelty", 1)) for s in stressors) / max(1, len(stressors)), 3)
    black_swan = sum(1 for s in stressors if int(s.get("novelty", 0)) == 5)
    floors_met = (not missing) and (len(stressors) >= MIN_STRESSORS)

    suggestions: list[str] = []
    for cid in missing:
        meta = cat_meta[cid]
        gap = meta["min_count"] - coverage.get(cid, 0)
        sample = "; ".join(meta.get("examples", [])[:2])
        suggestions.append(f"add {gap} more '{cid}' stressor(s); inspiration: {sample}")
    if novelty_avg < float(cat_doc.get("novelty_average_floor", 3.0)):
        suggestions.append(
            f"average self-assigned novelty {novelty_avg} is below {cat_doc.get('novelty_average_floor', 3.0)}; "
            "treat this as a prompt to look for stranger stressors, not a verdict"
        )
    if black_swan < BLACK_SWAN_FLOOR:
        suggestions.append(
            f"only {black_swan} stressors labelled novelty-5; look for events that would not appear "
            "on a standard risk register"
        )
    if len(stressors) < MIN_STRESSORS:
        suggestions.append(f"only {len(stressors)} stressors; aim for {MIN_STRESSORS}+ for a serious analysis")

    report = {
        "stressor_count": len(stressors),
        "category_coverage": coverage,
        "missing_categories": missing,
        "novelty_average": novelty_avg,
        "novelty_average_floor": float(cat_doc.get("novelty_average_floor", 3.0)),
        "black_swan_count": black_swan,
        "black_swan_floor": BLACK_SWAN_FLOOR,
        "suggestions": suggestions,
        "floors_met": floors_met,
        "notes": (
            "Novelty and black-swan counts are self-assigned labels. "
            "They describe the list; they do not certify diversity."
        ),
    }

    text = json.dumps(report, indent=2) + "\n"
    if args.out and args.out != "-":
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)

    if args.strict and not floors_met:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
