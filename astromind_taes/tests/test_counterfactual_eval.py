"""Offline unit tests for counterfactual notice and kinematic-tool arms."""
from __future__ import annotations

import json
from pathlib import Path
import re

from astromind_taes import counterfactual_eval as cf
from astromind_taes import oracle
from astromind_taes.render import parse_blocks
from astromind_taes.schemas import LABELS

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def _dev_records():
    path = DATA_DIR / "dev" / "records.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_noclaim_preserves_oracle_and_blocks():
    records = _dev_records()
    for r in records[:40]:
        p_nc = cf.build_noclaim_prompt(r["prompt_full"])
        b_orig = parse_blocks(r["prompt_full"])
        b_nc = parse_blocks(p_nc)
        assert b_orig["TASK"] == b_nc["TASK"]
        assert b_orig["TRACKING DATA"] == b_nc["TRACKING DATA"]
        assert b_orig["QUESTION"] == b_nc["QUESTION"]
        assert "Soft claim: No operator notice filed for this window." in b_nc["CONTEXT"]
        # Oracle ignores soft claims, so gold solution must remain 100% identical
        assert oracle.solve(p_nc) == oracle.solve(r["prompt_full"])
        if r["claim_type"] == "no_notice":
            assert p_nc == r["prompt_full"]


def test_trueclaim_plausibility_and_oracle_invariance():
    records = _dev_records()
    items = cf.prepare_cf_items(records, "TRUE_CLAIM")
    assert len(items) > 0
    for it in items:
        assert "NONCOOP_RPO" not in parse_blocks(it["prompt"])["CONTEXT"]
        assert "FRAGMENTATION" not in parse_blocks(it["prompt"])["CONTEXT"]
        orig = next(r for r in records if r["item_id"] == it["item_id"])
        assert oracle.solve(it["prompt"]) == oracle.solve(orig["prompt_full"])


def test_tool_summary_zero_label_leak_and_policy_invariance():
    records = _dev_records()
    forbidden = set(LABELS) | {"LOW", "MEDIUM", "HIGH"}
    by_fam_var_task = {(r["family_id"], r["variant"], r["task"]): r for r in records}

    for r in records:
        summary = cf.kinematic_tool_summary(r["prompt_full"])
        for word in forbidden:
            assert not re.search(rf"\b{re.escape(word)}\b", summary), f"Leaked {word} in {r['item_id']}"
        p_tool = cf.build_tool_prompt(r["prompt_full"])
        # Appending summary must not alter oracle table parsing
        assert oracle.solve(p_tool) == oracle.solve(r["prompt_full"])

    # Verify siblings with identical tracking & target geometry but opposite policy
    # context (e.g., GEO-PROX v1 NONE vs v2 APPROVED; LEO-PLANE v1 tight vs v2 wide;
    # FRAG-CAT v1 registered vs v2 unregistered) receive byte-identical summaries!
    families = sorted({r["family_id"] for r in records})
    checked_pairs = 0
    for fid in families:
        sample = next(r for r in records if r["family_id"] == fid)
        arch = sample["archetype"]
        if arch in ("GEO-PROX", "LEO-PLANE", "FRAG-CAT"):
            r1 = by_fam_var_task[(fid, 1, "intent")]
            r2 = by_fam_var_task[(fid, 2, "intent")]
            assert cf.kinematic_tool_summary(r1["prompt_full"]) == cf.kinematic_tool_summary(r2["prompt_full"])
            checked_pairs += 1
    assert checked_pairs >= 15


def test_tool_cot_arms_and_standalone_readout():
    records = _dev_records()
    for arm in ("TOOL_CONTROL", "TOOL_LOOP"):
        items = cf.prepare_cf_items(records[:12], arm)
        assert len(items) == 12
        assert all("Precomputed Kinematic Summary" in it["prompt"] for it in items)
    assert cf.CF_SYSTEM_PROMPTS["TOOL_CONTROL"] != cf.CF_SYSTEM_PROMPTS["FULL_TOOL"]
    assert cf.CF_SYSTEM_PROMPTS["TOOL_LOOP"] != cf.CF_SYSTEM_PROMPTS["FULL_TOOL"]
