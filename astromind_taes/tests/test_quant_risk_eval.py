"""Offline tests for 4-bit quantized risk-triage evaluation helpers."""
from __future__ import annotations

import json

from astromind_taes import quant_risk_eval


def test_extract_pred_risk_variants():
    assert quant_risk_eval.extract_pred_risk({"parse_status": "ok", "parsed_answer": {"risk": "HIGH"}}) == "HIGH"
    assert quant_risk_eval.extract_pred_risk({"parse_status": "ok", "parsed_answer": {"risk_level": "LOW"}}) == "LOW"
    assert quant_risk_eval.extract_pred_risk({"parse_status": "truncated", "parsed_answer": {"risk": "HIGH"}}) == "INVALID"
    assert quant_risk_eval.extract_pred_risk({"parse_status": "ok", "parsed_answer": {"risk": "UNKNOWN"}}) == "INVALID"


def test_compute_metrics_and_bootstrap_confusion():
    records = [
        {"item_id": "I1", "family_id": "F1", "truth": {"risk": "HIGH"}},
        {"item_id": "I2", "family_id": "F1", "truth": {"risk": "MEDIUM"}},
        {"item_id": "I3", "family_id": "F2", "truth": {"risk": "LOW"}},
        {"item_id": "I4", "family_id": "F2", "truth": {"risk": "LOW"}},
    ]
    preds = {"I1": "HIGH", "I2": "HIGH", "I3": "MEDIUM", "I4": "LOW"}
    fp_preds = {"I1": "HIGH", "I2": "MEDIUM", "I3": "LOW", "I4": "LOW"}
    stats = quant_risk_eval.compute_metrics_and_bootstrap(records, preds, fp_pred_map=fp_preds, n_boot=50, seed=7)
    assert stats["n_items"] == 4
    assert stats["n_correct"] == 2
    assert stats["high_recall_pct"] == 100.0
    assert stats["high_precision_pct"] == 50.0
    assert stats["over_escalations_total"] == 2
    assert stats["under_to_low"] == 0
    assert stats["diff_vs_fp16_pp"] == -50.0


def test_dry_run_verifies_frozen_320_risk_items(capsys):
    rc = quant_risk_eval.main(["--dry-run"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["dry_run"] is True
    assert out["target_items"] == 320
    assert out["records_sha256"] == quant_risk_eval.EXPECTED_RECORDS_SHA256
    assert out["system_prompt_sha256"] == quant_risk_eval.EXPECTED_SYS_PROMPT_SHA256
