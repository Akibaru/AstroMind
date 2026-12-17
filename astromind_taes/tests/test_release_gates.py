"""Release invariants and an independently executed corruption for every gate."""
from copy import deepcopy
from pathlib import Path
import re
import tempfile

import pytest

from astromind_taes import validation as v


@pytest.fixture(scope="session")
def gate_records():
    from astromind_taes.generate import generate_dataset
    return generate_dataset(split="dev", n_per_archetype=6, seed=20261123)


@pytest.mark.parametrize("number", range(1, 11))
def test_release_gate_positive(number, gate_records):
    result = getattr(v, f"gate_g{number}")(gate_records)
    assert result["passed"], result["details"]


def test_G1_counterexample(gate_records):
    """Dropping one low-SNR parameter item is a release failure, never a retry fix."""
    result = v.trigger_counterexample("G1", gate_records)
    assert not result["passed"]
    assert result["details"]["param_omissions"] == 1


def test_G2_counterexample(gate_records):
    assert not v.trigger_counterexample("G2", gate_records)["passed"]


def test_G3_counterexample(gate_records):
    assert not v.trigger_counterexample("G3", gate_records)["passed"]


def test_G4_counterexample(gate_records):
    """Semantic-label leakage must fail despite randomized option letters."""
    result = v.trigger_counterexample("G4", gate_records)
    assert not result["passed"]
    semantic = result["details"]["classifiers"]["intent"]["semantic_label"]
    assert semantic["primary_check"] is True
    assert semantic["permutation_replicates"] == 1000
    assert semantic["Q_ONLY_permutation_p"] <= .05
    assert any("intent/semantic_label: Q_ONLY" in error for error in result["details"]["errors"])


def test_G5_counterexample(gate_records):
    assert not v.trigger_counterexample("G5", gate_records)["passed"]


def test_G6_counterexample(gate_records):
    assert not v.trigger_counterexample("G6", gate_records)["passed"]


def test_G7_counterexample(gate_records):
    assert not v.trigger_counterexample("G7", gate_records)["passed"]


def test_G8_counterexample(gate_records):
    assert not v.trigger_counterexample("G8", gate_records)["passed"]


def test_G9_counterexample(gate_records):
    assert not v.trigger_counterexample("G9", gate_records)["passed"]


def test_G10_counterexample(gate_records):
    assert not v.trigger_counterexample("G10", gate_records)["passed"]


def test_G11_counterexample(gate_records):
    assert not v.trigger_counterexample("G11", gate_records)["passed"]


def test_G11_independent_generation(gate_records):
    from astromind_taes.generate import generate_dataset, write_dataset
    scratch = v.ROOT / ".validation_tmp"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as directory:
        left, right = Path(directory) / "a", Path(directory) / "b"
        write_dataset(gate_records, left)
        regenerated = generate_dataset(split="dev", n_per_archetype=6, seed=20261123)
        write_dataset(regenerated, right)
        result = v.gate_g11(left, right)
        assert result["passed"], result["details"]
        assert result["details"]["files"] > 0


def test_G11_rejects_same_directory_or_missing_evidence():
    assert not v.gate_g11(v.ROOT, v.ROOT)["passed"]
    assert not v.gate_g11(None, None)["passed"]


def test_G12_executes_all_counterexample_tests(gate_records):
    evidence = v.execute_counterexamples(gate_records)
    result = v.gate_g12(evidence)
    assert result["passed"], result["details"]
    assert result["details"]["executed"] == 11


def test_G12_rejects_absent_or_unexecuted_evidence(gate_records):
    assert not v.gate_g12(None)["passed"]
    evidence = v.execute_counterexamples(gate_records)
    evidence["checks"]["G4"]["executed"] = False
    assert not v.gate_g12(evidence)["passed"]


def test_G1_rejects_false_oracle_gold(gate_records):
    records = deepcopy(gate_records)
    row = next(row for row in records if row["task"] == "risk")
    row["truth"]["risk"] = "LOW" if row["truth"]["risk"] != "LOW" else "HIGH"
    assert not v.gate_g1(records)["passed"]


def test_G1_requires_complete_verbatim_risk_rule(gate_records):
    records = deepcopy(gate_records)
    row = next(row for row in records if row["task"] == "risk" and row["archetype"] == "GEO-PROX")
    row["prompt_full"] = row["prompt_full"].replace(
        "use THAT SAME target at both first and final epochs.", "use a target at each epoch.")
    assert not v.gate_g1(records)["passed"]


def test_G1_rejects_parameter_direction_and_tolerance(gate_records):
    records = deepcopy(gate_records)
    row = next(row for row in records if row["task"] == "param" and row["truth"]["maneuver_detected"])
    row["truth"]["direction"] = "N-" if row["truth"]["direction"] != "N-" else "T+"
    assert not v.gate_g1(records)["passed"]
    records = deepcopy(gate_records)
    row = next(row for row in records if row["task"] == "param" and row["truth"]["maneuver_detected"])
    row["prop_tol_mps"] *= 100
    assert not v.gate_g1(records)["passed"]


@pytest.mark.parametrize("task", ["intent", "param", "risk"])
def test_G1_rejects_stale_prompt_reference(gate_records, task):
    records = deepcopy(gate_records)
    row = next(row for row in records if row["task"] == task)
    row["ref_from_prompt"] = {}
    result = v.gate_g1(records)
    assert not result["passed"]
    assert any("ref_from_prompt" in error for error in result["details"]["errors"])


@pytest.mark.parametrize("fraction,passed", [(0.7, True), (0.9, False)])
def test_G1_enforces_oracle_headroom(gate_records, monkeypatch, fraction, passed):
    from astromind_taes import oracle
    records = deepcopy(gate_records)
    row = next(row for row in records if row["task"] == "param" and row["truth"]["maneuver_detected"])
    reference = dict(row["truth"], total_dv_mps=row["truth"]["total_dv_mps"] + fraction * row["prop_tol_mps"])
    row["ref_from_prompt"] = reference
    original_solve = oracle.solve
    monkeypatch.setattr(oracle, "solve", lambda prompt: reference if prompt == row["prompt_full"] else original_solve(prompt))
    result = v.gate_g1(records)
    assert result["passed"] is passed, result["details"]
    assert result["details"]["oracle_max_tol_fraction"] == 0.80


def test_G2_rejects_changed_shared_tracking(gate_records):
    records = deepcopy(gate_records)
    row = next(row for row in records if row["archetype"] == "GEO-PROX" and row["variant"] == 2)
    row["prompt_full"] = row["prompt_full"].replace("[TRACKING DATA]", "[TRACKING DATA]\nChanged observations")
    assert not v.gate_g2(records)["passed"]


@pytest.mark.parametrize("condition,withheld", [
    ("ctx_only", {"TRACKING DATA"}), ("obs_only", {"CONTEXT"}),
    ("q_only", {"CONTEXT", "TRACKING DATA"}),
])
def test_G2_requires_exact_placeholders_and_all_headers(gate_records, condition, withheld):
    from astromind_taes.render import BLOCK_ORDER, parse_blocks
    for row in gate_records:
        blocks = parse_blocks(row[f"prompt_{condition}"])
        assert tuple(blocks) == BLOCK_ORDER
        for block in withheld:
            assert blocks[block] == "[NOT PROVIDED]"
    records = deepcopy(gate_records)
    records[0][f"prompt_{condition}"] = records[0][f"prompt_{condition}"].replace(
        "[NOT PROVIDED]", "[NOT PROVIDED] ", 1)
    assert not v.gate_g2(records)["passed"]
    records = deepcopy(gate_records)
    block = sorted(withheld)[0]
    records[0][f"prompt_{condition}"] = records[0][f"prompt_{condition}"].replace(
        f"[{block}]\n[NOT PROVIDED]\n\n", "", 1)
    assert not v.gate_g2(records)["passed"]


def test_G5_no_notice_must_be_literal_and_nullable(gate_records):
    records = deepcopy(gate_records)
    row = next(row for row in records if row["claim_type"] == "no_notice")
    row["claim_consistent"] = False
    assert not v.gate_g5(records)["passed"]
    records = deepcopy(gate_records)
    row = next(row for row in records if row["claim_type"] == "no_notice")
    row["prompt_full"] = row["prompt_full"].replace(
        "Soft claim: No operator notice filed for this window.",
        "Soft claim: The operator filed a claim that no notice was filed.")
    assert not v.gate_g5(records)["passed"]


def test_G5_rendered_claim_must_match_metadata(gate_records):
    records = deepcopy(gate_records)
    family = next(row["family_id"] for row in records if row["claim_type"] != "no_notice")
    for row in records:
        if row["family_id"] == family:
            row["prompt_full"] = re.sub(r"(?m)^Soft claim:.*$",
                "Soft claim: The operator reports an unspecified activity.", row["prompt_full"])
    result = v.gate_g5(records)
    assert not result["passed"]
    assert any("does not match" in error for error in result["details"]["errors"])


@pytest.mark.parametrize("label", ["NONCOOP_RPO", "FRAGMENTATION", "NO_MANEUVER", "STATION_KEEPING"])
def test_G5_rejects_raw_enum_claims(gate_records, label):
    records = deepcopy(gate_records)
    row = next(row for row in records if row["claim_type"] != "no_notice")
    row["prompt_full"] = re.sub(r"(?m)^Soft claim:.*$",
        f"Soft claim: The operator reports {label}.", row["prompt_full"])
    result = v.gate_g5(records)
    assert not result["passed"]
    assert any("uppercase enum" in error for error in result["details"]["errors"])


def test_G5_active_claims_match_one_and_contradict_three(gate_records):
    from astromind_taes.generate import OPERATIONAL_CLAIM_LABELS
    for rows in v._families(gate_records).values():
        intent = [row for row in rows if row["task"] == "intent"]
        if intent[0]["claim_type"] == "no_notice":
            assert all(row["claim_consistent"] is None for row in rows)
        else:
            assert intent[0]["claim_type"] in OPERATIONAL_CLAIM_LABELS[intent[0]["archetype"]]
            assert sum(row["claim_consistent"] is True for row in intent) == 1
            assert sum(row["claim_consistent"] is False for row in intent) == 3


@pytest.mark.parametrize("text", ["Reliability grade: A", "Grade: E", "Reliability: C"])
def test_G5_rejects_reliability_grades(gate_records, text):
    records = deepcopy(gate_records)
    records[0]["prompt_full"] += "\n" + text
    assert not v.gate_g5(records)["passed"]


@pytest.mark.parametrize("text", ["NASA", "SATELLITE_SEPARATION", "{missing_value}",
                                  "{value:.2f}", "{object.name!r}", "delta = -0.2 m/s"])
def test_G7_rejects_each_hygiene_failure(gate_records, text):
    records = deepcopy(gate_records)
    records[0]["prompt_full"] = records[0]["prompt_full"].replace("[TRACKING DATA]", "[TRACKING DATA]\n" + text)
    assert not v.gate_g7(records)["passed"]


def test_G8_requires_sigma_for_every_displayed_channel(gate_records):
    records = deepcopy(gate_records)
    for row in records:
        row["noise_sigmas"].pop("RAAN_deg", None)
    assert not v.gate_g8(records)["passed"]


def test_G8_requires_displayed_and_recorded_sigma_agreement(gate_records):
    records = deepcopy(gate_records)
    row = next(row for row in records if row["task"] == "param")
    row["noise_sigmas"]["a_km"] *= 2
    result = v.gate_g8(records)
    assert not result["passed"]
    assert any("displayed and recorded a_km sigmas differ" in error for error in result["details"]["errors"])


def test_G8_requires_display_precision_finer_than_sigma(gate_records):
    from astromind_taes.render import join_blocks
    records = deepcopy(gate_records)
    row = next(row for row in records if row["snr_tier"] == "high")
    blocks = v._blocks(row)
    lines = blocks["TRACKING DATA"].splitlines()
    for index, line in enumerate(lines):
        if "T" in line and "Z|" in line:
            cells = line.split("|")
            cells[1] = f"{float(cells[1]):.1f}"
            lines[index] = "|".join(cells)
            break
    blocks["TRACKING DATA"] = "\n".join(lines)
    row["prompt_full"] = join_blocks(blocks)
    result = v.gate_g8(records)
    assert not result["passed"]
    assert any("display quantization exceeds" in error for error in result["details"]["errors"])


def test_blind_bounds_cover_every_required_stratum(gate_records):
    bounds = v.gate_g3(gate_records)["details"]["bounds"]
    assert len(bounds) == 11
    for key, conditions in bounds.items():
        assert conditions["CTX_ONLY"]["family_exact_feasibility"] == 0
        assert conditions["CTX_ONLY"]["accuracy_upper_bound"] <= .5
        if key.split("/")[1] in v.INTEGRATED:
            assert conditions["OBS_ONLY"]["family_exact_feasibility"] == 0


def test_G4_grouped_folds_have_no_family_overlap(gate_records):
    rows = [row for row in gate_records if row["task"] == "intent"]
    folds = v._folds(rows)
    assert len(folds) == 5
    for train, test in folds:
        assert not {rows[index]["family_id"] for index in train} & {rows[index]["family_id"] for index in test}


def test_G4_runs_full_family_permutation_count(gate_records):
    result = v.gate_g4(gate_records)
    assert result["passed"], result["details"]
    classifiers = result["details"]["classifiers"]
    assert set(classifiers["intent"]) == {"semantic_label", "option_letter"}
    assert classifiers["intent"]["semantic_label"]["primary_check"] is True
    for measured in (*classifiers["intent"].values(), classifiers["risk"]):
        assert measured["folds"] == 5
        assert measured["permutation_replicates"] == 1000
        assert measured["estimator_refit"] is True
        assert measured["Q_ONLY_permutation_p"] > .05
        assert measured["CTX_ONLY_accuracy"] <= measured["G3_ctx_bound"] + .02


def test_diagnostics_are_grouped_and_stratified(gate_records):
    result = v.diagnostics(gate_records)
    assert len(result["shallow_physics"]) == 33
    assert len(result["intent_claim_to_risk"]) == 5
    assert result["intent_claim_risk_counts"]
    for row in result["shallow_physics"]:
        assert 0 <= row["accuracy"] <= 1
        assert 0 <= row["OBS_ONLY_upper_bound"] <= 1
