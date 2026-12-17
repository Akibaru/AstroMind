"""Offline verification tests for the real-world public TLE validation subset."""
from __future__ import annotations

import json
from pathlib import Path

from astromind_taes import oracle, tokens
from astromind_taes.real_tle_bench import build_real_tle_dataset

PACKAGE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PACKAGE_DIR / "real_tle" / "raw"


def test_real_tle_build_oracle_anonymization_and_determinism(tmp_path):
    out_a = tmp_path / "run_a"
    out_b = tmp_path / "run_b"
    summary_a = build_real_tle_dataset(RAW_DIR, out_a, seed=20261124)
    summary_b = build_real_tle_dataset(RAW_DIR, out_b, seed=20261124)
    assert summary_a == summary_b
    assert summary_a["cases"] == 10
    assert summary_a["items"] == 20
    assert summary_a["oracle_accuracy"] == 1.0

    records = [json.loads(l) for l in (out_a / "records.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(records) == 20
    forbidden = ("fengyun", "sentinel", "jason", "cryosat", "cosmos", "iridium", "china", "russia", "nasa", "esa")
    for row in records:
        assert tokens.token_count(row["prompt_full"]) <= 2000
        low = row["prompt_full"].lower()
        assert not any(w in low for w in forbidden), f"Leaked real entity in {row['item_id']}"
        ans = oracle.solve(row["prompt_full"])
        assert ans == row["ref_from_prompt"]
        if row["task"] == "intent":
            assert ans["label"] == row["truth"]["label"]
            assert ans["letter"] == row["truth"]["letter"]
        elif row["task"] == "risk":
            assert ans["risk"] == row["truth"]["risk"]
        else:
            assert ans["maneuver_detected"] == row["truth"]["maneuver_detected"]
